# VocalScope · Software Architecture and Development Tools Report

**Phase 4 · Version 1.0 · 30 November 2026**  
Sude Yıldırım (230201075) and Yasin Taha Eker (230201042)

## 1. Purpose, scope and reading path

A singer at a desktop presses the “Start recording” button and sings the chorus. The browser captures the sound, measures the pitch and draws the first trace point on screen within about 120 ms. When the user says “Finish and save”, the audio goes to the server with an idempotency key held in the tab. The server writes the audio to a private object store and the attempt to the relational database, then returns the D1 identifier. When the user requests an analysis, a separately running worker takes the job from the queue. The worker measures, against the reference, a note transition that is +220 ms late in the [24000, 24800) ms evidence window of D1, and publishes this finding. When the user selects the finding, the server re-checks ownership and the evidence chain, and reads from the store only the bytes of that interval. The [40000, 40800) ms clip of reference R1 is opened with a separate request. If the external explanation service is on, only “note transition, +220, ms” crosses the boundary. This report decides which software, in which process and with which tool, carries out each step of this path.

This report is the third of the three documents the course requires before coding, and it is submitted as a separate document. The [Product Definition](01-urun-tanimi.md) describes the experience the user will have. The [System Requirements Report](02-sistem-gereksinimleri.md) defines 28 requirement IDs. These are FR-01–FR-10, OLC-01–OLC-03, VER-01–VER-04, SRV-01–SRV-03, NFR-01–NFR-05 and KST-01–KST-03. The [Verification and Work Plan](02-dogrulama-ve-is-plani.md) gives the acceptance scenarios KAB-01–KAB-26, the work items IS-00–IS-08 and the U-day schedule. The [System Design Report](03-sistem-tasarimi.md) contains the design decisions TK-01–TK-10 and the UML views. TK-10 left the choices of domain name, hosting, runtime, analysis libraries and deployment tool to this report. This report closes TK-10 and the “separate architecture and tools report” condition of KST-03. The format requirements come from the [course guidelines](taslak/project-proposal-guidelines%20%281%29.pdf).

This report decides on four subjects. The first is the technology stack and the version principle. The second is the architectural style, that is, the components and the direction of dependencies between them. The third is deployment, environments, backup and operations. The fourth is the repository layout, the development process, the quality gates and the test strategy. It gives no measured results. All numbers in the report, such as 300 ms, ±150 ms and 90%, are goals that will be tested with the relevant KAB scenario during implementation. The 120 ms in the latency budget and the token counts in the cost table are also estimates that are not based on measurement. They will be replaced with real values after the first pilot.

Decisions are referred to by the identifiers MK-01–MK-18. The requirement and acceptance IDs each decision depends on are in the decision matrix in Section 3, and the component and tool that correspond to every requirement are in Section 13. The reader can first read the architectural drivers in Section 2 and then the decisions in Section 3. Sections 4–7 describe the browser, server, worker and data layers; Sections 8–10 describe deployment, security and operations; Sections 11–12 describe the development process and testing. Section 14 gives the risks, cost and schedule, and Section 15 gives the gate for moving on to coding. The same terms as in 03 are used throughout this report. **Attempt** is a performance that the user sings once. **Analysis version** is one analysis of one attempt. **Evidence window** is the [start, end) ms interval on which a measurement is based. **Measurement** is a numeric value with a unit. **Finding** is the sentence in which a measurement is presented to the user. **Reference version** is a prepared reference source. **Worker** is the analysis process. **Lease** is the worker's time-limited claim on a job.

## 2. Architectural drivers

The requirements that influence the architecture most are those that would be expensive to correct after a wrong structure has been chosen. For example, the 300 ms limit of NFR-01 rules out, from the start, sending the pitch measurement to the server and back. The 30-day backup limit of VER-04 determines the retention setting of the backup tool. Table 1 lists ten drivers with their source IDs and the architecture's response to each.

Table 1. Architectural drivers and the architecture's response

| Driver | Source ID | Architectural response |
| --- | --- | --- |
| Live trace latency p95 ≤ 300 ms | NFR-01, FR-03, KAB-03 | Pitch is measured in the browser, inside an AudioWorklet and a Web Worker. There is no network path. The estimated budget is 120 ms. |
| Playback accuracy ±150 ms | NFR-02, FR-06, KAB-06 | The recording is stored as WAV/PCM. Milliseconds are converted to sample counts. There is no codec pre-skip. |
| Ownership on every byte | VER-03, KAB-16 | Audio flows only through the API. Every request and every Range chunk is checked against the session and ownership. The object store has no public URL. |
| 24 hours and 30 days for deletion | VER-04, KAB-17 | An hourly maintenance loop in the worker. The oldest backup is at most 28 days old (limit 30 days). The deletion ledger is kept outside the backup set. |
| External language model boundary and outage | SRV-02, SRV-03, KAB-19, KAB-20 | The `ExplanationProvider` port, an allow-list, a schema-bound response, a 4 s time limit and a local template. The default provider is local. |
| Analysis versions | VER-01, VER-02, KAB-14, KAB-15 | The analysis version carries the processor version. Publication is done in a single database transaction, with a lease token check. |
| One attempt for a lost response | FR-02, SRV-01, KAB-02, KAB-18 | An idempotency key (`Idempotency-Key`), a request digest and a uniqueness constraint. The browser keeps the key in the tab. |
| Accessibility and devices | NFR-03, NFR-04, KAB-21, KAB-22 | React Aria components and a text equivalent of the chart. Automated end-to-end tests run on Chromium and WebKit; five device profiles are tested manually in KAB-22. |
| Relational data and live domain name | KST-01, KST-02, KAB-24, KAB-25 | 18 tables in PostgreSQL 18. Automatic HTTPS with Caddy and a `.app` domain name. |
| Two-person team and small budget | KST-03, IS-00–IS-08 | A single VPS, Docker Compose and a modular monolith. There is no extra queue server. The monthly cost is about €63 plus a small usage fee. |

The first two rows of Table 1 are linked. Because the browser already keeps the audio blocks in memory for the live trace, the same blocks also become the recording file. This way, the audio shown on screen and the stored audio rest on the same sample counter. For example, if the user moved to the second note at 24.22 seconds in the recording, this moment is sample 1,162,560 of the stored WAV file at 48 kHz. When the clip is played, playback starts from the same sample. The last row limits all the other responses. Every extra process, every extra database and every extra cloud service is one more part that two people must monitor and back up. For this reason, meeting a requirement with existing components was considered before adding a new infrastructure component. The decision records in Section 3 show how this principle was applied in each choice.

## 3. Architectural style and decision records

### 3.1 Modular monolith, hexagonal core and separate worker

The system consists of two processes built from a single code base. The web API answers user requests quickly. The analysis worker does the audio computations, which can take seconds, outside the request time. Both processes share the same domain package (`packages/domain-py`). This way, the interval rule, the cent difference and the condition of at least three attempts for a trend are defined in one place. The inside of the API follows a hexagonal layout. The domain model and application services are independent of the framework. The database, the object store and the language model are used only through port interfaces. The port interfaces are defined in the shared domain package. For this reason, the API and the worker import the same interfaces, and the worker never depends on the `services/api` package. A microservice structure was rejected because, for a two-person team, it brings the load of separate deployment, separate monitoring and contracts between services. A serverless structure was also rejected. The long decoding of audio files and the cold start of ONNX models do not fit the limits of serverless functions. Moreover, the queue and deletion race, which can be solved with a single database transaction, would have turned into a distributed coordination problem.

Figure 1 shows VocalScope as a single software system at the C4 context level. The figure is read from left to right. On the left there are three people: the recording owner, the sessionless visitor and the developer team. On the right there are five external systems: GitHub, the Anthropic API, the remote backup store, the DNS provider and Let's Encrypt. The label of each arrow gives the relationship and, in square brackets, the technology. For example, the arrow to Anthropic carries the label “[HTTPS, JSON schema, 4 s]”. This label says that the external explanation is only a schema-bound JSON request and that nothing is awaited if no reply comes within 4 seconds. The note under the figure states that the system sends no e-mail. The e-mail address is only a login identity, so no SMTP service is connected. In the first version, password reset is done only by an administrator command (MK-15).

![VocalScope's relationships with the recording owner, the visitor and the developers, and with the Anthropic API, the backup store, DNS, Let's Encrypt and GitHub](mimari/sekiller/A01.svg)

Figure 1. VocalScope and the people and systems around it (C4 context view)

Figure 2 opens up the inside of the same system at the C4 container level. The user enters the single-page application (React 19.3) in the browser. This application sends all its requests to the edge server (Caddy 2.11). Caddy forwards the `/api/v1` path to the web API (FastAPI, Python 3.14) on the internal network and serves the other paths as static files. The API and the analysis worker connect to the same PostgreSQL 18 database with SQL and to the same Garage object store with the S3 API. The job queue is not a separate server. It is the `state` and `lease_until` fields in the `analyses` and `reference_versions` rows. The backup job encrypts the database and the objects and copies them to the remote store over SFTP. The monitoring stack collects metrics and logs. The only arrow to Anthropic leaves from the API. The browser and the worker never connect to the external language model. This separation meets, at the structural level, the “external request only from the server” condition of SRV-02.

![Container view in which the browser application connects to the API through Caddy, the API and the worker connect to PostgreSQL and Garage, and the backup job connects to the remote store](mimari/sekiller/A02.svg)

Figure 2. Containers and the protocols between them (C4 container view)

### 3.2 Technology stack decision matrix

Table 2 summarises the eighteen decisions with the area, the choice, the options considered and the criterion that decided it. The deciding criterion column shows which of the options came out ahead and because of which requirement. For example, dropping MinIO for the object store is not a matter of taste. The repository of its community edition was archived in April 2026 and its ready-made images are no longer published ([minio/minio](https://github.com/minio/minio)).

Table 2. Technology stack decision matrix

| Area | Choice | Options considered | Deciding criterion |
| --- | --- | --- | --- |
| MK-01 · Architectural style | Modular monolith, hexagonal API, separate worker | Microservices, serverless functions | Two-person operation, consistency in a single transaction |
| MK-02 · Front end | React 19.3, TypeScript 6.0, Vite 8, React Router 8, TanStack Query 5, Tailwind 4, React Aria | Vue/Nuxt, Svelte, Radix UI | Accessible ready-made components (NFR-03) |
| MK-03 · Browser audio | AudioWorklet, Web Worker, pitchy (McLeod), uPlot | ScriptProcessor, measurement on the server | 300 ms p95 (NFR-01) |
| MK-04 · Recording format | WAV, PCM 16-bit, mono, real rate | Opus/WebM with MediaRecorder | ±150 ms accuracy (NFR-02) |
| MK-05 · API | Python 3.14, FastAPI 0.165, Pydantic 2, Uvicorn | Django, Litestar | Same language as the audio libraries |
| MK-06 · Contract | OpenAPI 3.1.1, Spectral, oasdiff, Schemathesis, openapi-fetch | Schema generated from code | Catching breaking changes in the PR (SRV-01) |
| MK-07 · Data | PostgreSQL 18, SQLAlchemy 2.1, psycopg 3, Alembic | PostgreSQL 19, MySQL | Stable version, UUIDv7 identifiers (KST-01) |
| MK-08 · Queue | PostgreSQL table queue, `SKIP LOCKED`, 60 s lease | Celery + Redis, Procrastinate | Solving the deletion race in one transaction (VER-04) |
| MK-09 · Analysis | ffmpeg, librosa pYIN, RMVPE, Silero VAD, own syllable code | CREPE, Basic Pitch, Demucs as default | Licence and closed-set result (OLC-01–03) |
| MK-10 · Object store | Garage 2.6, three private buckets (object containers) | MinIO CE, SeaweedFS, Hetzner Object Storage | Maintained, single node, no versioning |
| MK-11 · Backup | pgBackRest 2.60, restic 0.20, Storage Box | WAL-G, Borg | 30-day limit, restore drill |
| MK-12 · Edge | Caddy 2.11, caddy-ratelimit | Nginx + certbot, Traefik | Automatic HTTPS, short configuration |
| MK-13 · Hosting | Hetzner CPX42, Ubuntu 26.04, Docker 29, Compose v5 | CCX23, managed PaaS | Fixed monthly cost, data in the EU |
| MK-14 · Domain name | `.app`, CAA record | `.com`, `.dev` | HSTS-preloaded domain (KST-02) |
| MK-15 · Identity | Opaque `__Host-` cookie, Argon2id | JWT, external identity provider | Session revocable on the server (VER-03) |
| MK-16 · External explanation | `ExplanationProvider`, Anthropic SDK, `claude-opus-5-5` | Local template only, another provider | Schema-bound output, switchable flag (SRV-02) |
| MK-17 · Observability | structlog, OpenTelemetry, Prometheus, Grafana, Loki, Alloy | Promtail, hosted APM | Secret data never enters the log |
| MK-18 · Supply chain | SOPS + age, SHA-pinned Actions, Dependabot, cosign | Plain `.env`, pinning by tag | The 2026 Trivy incident |

In Table 2, the reason for some choices rests on a version detail. TypeScript 7.0 is the newest version, but the typescript-eslint and openapi-typescript packages still depend on the 6.0 line. For this reason, building and code generation are done with 6.0. TypeScript 7 remains optional for fast type checking only ([TypeScript 6.0 announcement](https://devblogs.microsoft.com/typescript/announcing-typescript-6-0/)). React Router 8 was chosen because support for v6 has ended ([React Router v8](https://remix.run/blog/react-router-v8)). Vite 8 moved the build to Rolldown ([Vite 8 announcement](https://vite.dev/blog/announcing-vite8)). The minimum browser versions of Tailwind 4 (Safari 16.4) are compatible with the NFR-04 profiles ([Tailwind compatibility](https://tailwindcss.com/docs/compatibility)). Because Python 3.13 now receives only security fixes, the runtime is 3.14 ([Python version status](https://devguide.python.org/versions/)). PostgreSQL 19.0 was released nine days before this report. For this reason 18 is used, and the choice will be reconsidered after 19.2 ([PostgreSQL versioning policy](https://www.postgresql.org/support/versioning/)).

### 3.3 Version principle

The versions in this report were verified on 28 November 2026 from the packages' own registries and project pages. The versions are pinned with lock files (uv.lock, pnpm-lock.yaml, image digests) at the first implementation commit. In the dependency manifest the major and minor versions are written, and the patch version comes from the lock file. For example, FastAPI is declared as `fastapi==0.165.*`. FastAPI is still on the 0.x line, and in the minor versions of October 2026 fixes were released that changed the meaning of forms and bodies ([FastAPI release notes](https://fastapi.tiangolo.com/release-notes/)). For this reason, a minor version upgrade is done in a separate PR, with contract tests. Container images are pulled by the `@sha256:` digest, not by tag. Node.js 26 LTS (supported until April 2029) and pnpm 12 are pinned with the `packageManager` field ([Node.js releases](https://nodejs.org/about/releases/)). Dependabot opens weekly update PRs. No PR is merged without passing all the quality gates in Section 11.

### 3.4 Decision records

The paragraphs below give the eight decisions that are most expensive to change later, in the form of an architecture decision record. Each record contains the context, the decision and the accepted consequences of the decision. If a decision changes, the new record refers to the old identifier and the old record is not deleted.

**MK-01 · Modular monolith and separate worker.** *Context.* The two-person team will run all server work except the live trace on a single VPS. An audio analysis can take seconds, but session and history requests must answer quickly. *Decision.* One repository, one domain package, two processes: the web API and the analysis worker. The hexagonal layout is applied inside the API, and the domain model imports no framework. *Consequence.* The race between deletion and a late result is resolved in the same database by lock order. When the worker slows down, the API keeps answering. The cost is that the two processes must be deployed together with the same version of the domain package. For this reason, the API and worker images are built from the same commit.

**MK-03 and MK-04 · Measurement in the browser and WAV recording.** *Context.* NFR-01 requires p95 ≤ 300 ms from sound to screen. NFR-02 requires ±150 ms accuracy in the stored audio. Compressed formats such as Opus add pre-skip samples at the start and can shift time depending on the decoder. *Decision.* Pitch is measured in the browser with an AudioWorklet and a Web Worker. The recording is sent uncompressed, as mono 16-bit PCM WAV, at the device's real sampling rate. MediaRecorder is not used. *Consequence.* A one-minute recording at 48 kHz is about 5.8 MB. This is about ten times a compressed format. In return, the byte position of a millisecond is calculated directly, and no decoding is needed for a clip. On the base network profile (5 Mbit/s upload), the upload time for a one-minute recording is about 9 seconds. This time is shown to the user in the “Sending” state.

**MK-08 · PostgreSQL as the queue.** *Context.* VER-02 requires the same job to be returned when the same request is repeated, and VER-04 requires that a late result of a deleted attempt is not published. These two conditions require the job state and the deletion state of the attempt to be read together and consistently. *Decision.* The job queue is the state fields in the `analyses`, `reference_versions` and `analysis_reference_inputs` tables. The worker takes a job with `FOR UPDATE SKIP LOCKED` and extends the 60-second lease every 20 seconds. No attempt counter is kept. The final limit of a job is the `ANALYSIS_MAX_AGE` setting, measured from the `queued_at` moment (default 30 minutes). *Consequence.* There is no Redis or separate broker, and there is no second state store to back up. The cost is that it does not scale to hundreds of jobs per second. The expected load of the first version is a few jobs per minute. This load is small for a table queue.

**MK-09 · Analysis libraries.** *Context.* OLC-01 requires ≥80% accuracy within ≤50 cents on instrumental recordings, and OLC-03 requires a wrong-pitch rate of ≤5% in negative groups. librosa 1.0 removed the MP3 reading path ([librosa changelog](https://librosa.org/doc/latest/changelog.html)). The licence of the Demucs weights is unclear. *Decision.* Decoding is done with ffmpeg. librosa pYIN is used for the pitch of the person's own voice, and RMVPE for the vocal melody of an instrumental reference. RMVPE runs once in the reference-preparation job. Silero VAD is used for pauses, and our own code for syllable rate. Source separation (htdemucs) is not on the default path; it is only tried as a candidate in the evaluation. *Consequence.* GPL-licensed libraries are used only in the offline `eval` group; the licence of the ffmpeg build depends on the condition in 6.3. The choice of method is not final. If a method does not pass the KAB-11–KAB-13 thresholds on the closed set, it is not released and the fallback candidate (torchcrepe) is tried.

**MK-10 · Garage object store.** *Context.* Audio files are too large to put in the database and, under VER-03, must never be opened with a public URL. The MinIO community edition is no longer maintained. *Decision.* Single-node Garage 2.6 is used with three private buckets: `attempt-audio`, `reference-audio`, `tmp-uploads`. In development, the file-system adapter of the same `ObjectStore` port can also be used. *Consequence.* Garage offers neither object versioning nor object lock ([Garage S3 compatibility](https://garagehq.deuxfleurs.fr/documentation/reference-manual/s3-compatibility/)). For deletion this is an advantage: a deleted object leaves no hidden old version. The cost is that backups cannot rely on S3 versioning. For this reason the objects are backed up separately with restic.

**MK-11 · Backup and deletion ledger.** *Context.* VER-04 requires active copies to be deleted within 24 hours and backup copies within 30 days, and requires that deletion tombstones are applied before access when restoring. *Decision.* PostgreSQL is backed up with pgBackRest and the objects with restic, encrypted, to a Hetzner Storage Box. The oldest backup lives at most 28 days (limit 30 days). The deletion ledger is an append-only file and is kept outside the backup set. *Consequence.* When returning from an old backup, the ledger is replayed, and a deleted record is deleted again before user access is opened. pgBackRest remained “unmaintained” for three weeks in April–May 2026 and then became active again with sponsor support ([pgBackRest](https://pgbackrest.org/)). For this risk, the fallback is WAL-G 3.

**MK-13 · Single VPS and Docker Compose.** *Context.* KST-02 requires an application running on a live domain name. The team preferred an environment with a predictable monthly cost and data that stays in the European Union. *Decision.* Hetzner Cloud CPX42 (8 shared vCPUs, 16 GB, Finland), Ubuntu 26.04 LTS, Docker Engine 29 and Compose v5 are used. Staging is a separate compose project on the same machine. *Consequence.* The whole system depends on the failure of a single machine. This risk is managed in Section 14 with the time to return from backup to a new machine. On shared vCPUs, a neighbouring load can lengthen the analysis time. If the worker's queue metrics show this, the move is to the dedicated 4-vCPU CCX23 (about €73.49/month) ([Hetzner Cloud prices](https://www.hetzner.com/cloud/regular-performance/)).

**MK-16 · External explanation port.** *Context.* SRV-02 requires that only allow-listed numeric fields go outside, and SRV-03 requires the product to keep working when the external service is down. FR-07 requires that the explanation is not separated from the measurement. *Decision.* The `ExplanationProvider` port has two adapters: `LocalTemplate` and `AnthropicAdapter`. The `EXPLANATION_PROVIDER=local|anthropic` flag selects which is used, and the default is `local`. The Anthropic adapter calls the `claude-opus-5-5` model with low effort (reasoning level) and with structured output. *Consequence.* When the flag is off, the number of external requests is zero, and the first step of KAB-19 can be tested directly. When it is on, every response is compared with the local measurement. A response that does not match, arrives late or is rejected is replaced by the local template. Details are in Section 9.

## 4. Browser architecture

### 4.1 Audio pipeline and latency budget

In the browser, two paths share the same audio blocks. The live trace path carries each block to pitch measurement and drawing. The recording path accumulates the same blocks and, at the moment of “Finish and save”, turns them into a single file. Figure 3 shows these two paths at the top and the bottom, and the latency budget at the very bottom. The square brackets in the boxes say in which thread the component runs. For example, CaptureWorklet is in the audio thread, PitchWorker is in a separate Web Worker, and TraceRenderer is in the main thread. Because measurement and drawing are in separate threads, a heavy React update does not hold up the pitch computation.

![Pipeline in which microphone audio goes through the AudioWorklet, Web Worker and drawing steps to the screen, and the same blocks go to the server as a WAV file with an idempotency key](mimari/sekiller/A03.svg)

Figure 3. Browser audio pipeline and latency budget

On the live path, `getUserMedia` opens the microphone with echo cancellation, noise suppression and automatic gain turned off. These processes can change the pitch and add latency. CaptureWorklet receives the browser's fixed 128-frame audio quanta and writes them to a ring buffer. At 48 kHz one quantum is 2.7 ms. When 2048 samples have accumulated in the buffer, the packet goes to PitchWorker through the `MessagePort`. PitchWorker computes the fundamental frequency and the clarity value with the pitchy library, which implements the McLeod method. If the clarity is below 0.9, it returns a gap and its reason instead of a point. TraceRenderer draws the new points on the uPlot canvas inside `requestAnimationFrame`. The target is drawn dashed and the person's trace as a solid line, and the gap is shown with a pattern (TK-09).

The latency budget is the sum of the five parts in the bottom strip of Figure 3. The input latency (device and `AudioContext.baseLatency`) is about 20 ms. The pitch window is 2048 / 48000 = 42.7 ms. The computation is under 5 ms. Waiting for the next drawing frame is at most 16.7 ms on a 60 Hz display. Composition and presentation on screen are about 33 ms. The total is 20 + 42.7 + 5 + 16.7 + 33 ≈ 117 ms, or a round 120 ms. This leaves a margin of about 180 ms against the 300 ms limit of NFR-01. On a device running at 44.1 kHz the window is 46.4 ms and the total increases by about 4 ms. This budget is an estimate. The real value is measured in the KAB-03 set-up on every desktop profile with at least 100 marked events. Intermediate steps are marked with `performance.mark` under the names `vs:capture`, `vs:pitch` and `vs:draw`. In production, no latency telemetry is collected from the browser. Measurement is done only in the test set-up.

### 4.2 Sampling rate

`AudioContext` is opened without specifying a sampling rate, and the application reads the real rate from `ctx.sampleRate`. Safari and iOS use 48 kHz on most hardware. WebKit bug reports state that the requested rate can differ from the device rate, and that distortion occurs when 44.1 kHz is forced with an AudioWorklet ([WebKit 274507](https://bugs.webkit.org/show_bug.cgi?id=274507)). In Firefox, connecting a microphone to a context opened at a rate different from the device gives an error ([Bugzilla 1388586](https://bugzilla.mozilla.org/show_bug.cgi?id=1388586)). For this reason the rate is assumed nowhere. The real rate is written to the WAV header. The server downsamples the audio to 16 kHz for analysis, but time inside the recording is always the original sample count divided by the original rate (TK-03). For example, sample 1,152,000 at 48 kHz and sample 1,058,400 at 44.1 kHz are the same 24,000 ms moment. If a device change, such as switching to Bluetooth headphones, changes the context rate, the recording stops and the user is told “The audio device changed, you can save the part captured so far” (FR-01).

### 4.3 Recording format and upload

The PCM accumulator collects the blocks as Float32 throughout the recording. At the end, WavEncoder converts them into a mono, 16-bit PCM WAV file. The attempt upload accepts only `audio/wav`. A reference upload, on the other hand, can be WAV or MP3 (FR-04). In the first version, the longest duration of an attempt is 10 minutes. At 48 kHz this is about 58 MB and stays below the 64 MB body limit in Caddy. The temporary audio is kept only in tab memory. It is not written to IndexedDB or any other persistent browser store, because on a shared computer it could remain there without the owner's knowledge.

At the moment of “Finish and save”, UploadQueue generates a random UUID idempotency key and keeps it with the file in tab memory. ApiClient sends the file as multipart with `POST /api/v1/attempts` and the `Idempotency-Key` header. The server returns 201 for a new attempt and 200 for a repeat with the same key and the same content. If the connection drops before a response arrives, UploadQueue retries with the same key and the same bytes at intervals of 1, 2, 4 and 8 seconds. Then it shows the “Try saving again” button. If the user tries to close the tab while a recording has not been sent, the `beforeunload` event opens the browser's leave warning (TK-02). When the user records a new reading, a new key is generated. This way, the two separate performances in KAB-02 become two separate attempts, while the repeat of a lost response remains a single attempt.

### 4.4 Clip playback

ClipPlayer requests a clip with `GET /api/v1/attempts/{attemptId}/clip/audio`. The server returns a short WAV response covering the requested [start, end) interval. ClipPlayer decodes this response with `decodeAudioData` and plays it from the exact first sample with an `AudioBufferSourceNode`. The whole of a long recording, on the other hand, is streamed with an `<audio>` element and HTTP Range requests. Because Safari requires the server's byte range support for media elements, the API returns `Accept-Ranges: bytes`. The D1 clip and the R1 clip are two separate buttons, and each uses the clock of its own source. The 24,000 ms moment of D1 is matched to the 40,000 ms moment of R1, but the two requests are independent of each other (FR-06). When the session is closed, the player stops and the decoded buffers are released.

### 4.5 Mobile scope

Under NFR-04, history, result review and clip playback are supported on Android Chrome and iOS Safari, and recording is not supported. The application is the same single-page application. On a phone the main entry is the history list. The recording screen is reached only if the screen width suits the desktop layout and the browser reports AudioWorklet support. Otherwise the text “Recording is not supported on this device. You can open your history and listen to your recordings” appears. The distinction does not rely on the user agent string, because this string is not reliable across browsers. On a phone, two readings with pauses of 280 ms and 320 ms can be opened and listened to as A/B. This use is tested in KAB-22 on two mobile profiles.

### 4.6 Accessibility

Interactive controls are built with React Aria Components. Buttons, number fields for the start and end milliseconds, a slider for key selection and a dialog for deletion confirmation come with keyboard focus and ARIA roles ready-made. Radix UI was also considered. React Aria was chosen because of its detailed documentation of keyboard and screen reader behaviour. Tailwind determines only the appearance. Colour alone carries no meaning: the target is shown with a dashed line and the “target” label, the person's trace with a solid line, and the gap with a pattern and a reason text (NFR-03).

Announcements to the screen reader are made only on a change of state. Changes such as recording started, stopped, sending, saved and selection completed are announced through an `aria-live="polite"` region. Continuously changing pitch values are not read out. Instead, next to the chart there is a text summary updated every second. For example, “Last 3 seconds: around 392 Hz, 12 cents below the target. 1 gap: silence.” The user can focus on and read this text at any time. Selecting a finding with the keyboard fills the start and end fields with 24000 and 24800. The accessible name of the play button is of the form “Play D1 recording between 24.00 and 24.80 seconds”. In the end-to-end tests, axe-core checks these rules on every page. Screen reader and keyboard tasks are additionally tested manually in KAB-21.

### 4.7 Generated API client and server state

The web client does not write the contract by hand. openapi-typescript generates the `schema.d.ts` types from the `contracts/openapi.yaml` file. ApiClient is built on openapi-fetch with these types. If a field's name changes in the contract, the TypeScript build breaks and the error is seen in the PR. The generated file is kept in the repository. CI regenerates the file and fails if there is a difference. Server data is held in the TanStack Query cache. The analysis state query is refreshed every 2 seconds only in the `pending` and `processing` states. When the state becomes `ready`, `insufficient` or `failed`, refreshing stops. This way the “reading opens no new job” condition of KAB-18 is also kept in the client: reading a state is always a `GET` request. Page transitions are defined in the data router mode of React Router 8.

## 5. Server architecture

### 5.1 Hexagonal layout

The components of the web API are shown in Figure 4 at the C4 component level, in a hexagonal layout. In the middle of the figure is the application core: the application services, the domain model and the port interfaces. The domain model and port interfaces live in the shared domain package (`packages/domain-py`). The worker imports the same ports from this package and never imports the `services/api` package. On the left are the driving adapters, that is, the middleware and the FastAPI routers. On the right are the driven adapters, that is, PostgreSQL, S3, Anthropic, the local template and the clock. All dependency arrows point inward, towards the domain model. For example, ClipService does not know Garage directly. It calls the `ObjectStore` port, and in production a boto3-based S3 client implements this port. In unit tests, the same port is replaced with an in-memory fake. This direction is preserved by the `app/domain` package importing no framework, and it is checked in CI with import-linter.

![Hexagonal layout in the web API, where routers use the application services, the services use the domain model and ports, and the PostgreSQL, S3, Anthropic and local template adapters implement the ports](mimari/sekiller/A04.svg)

Figure 4. Web API components: hexagonal layout

The application services are one class per operation: AttemptService, ReferenceService, AnalysisService, ClipService, ComparisonService, SummaryService, ExplanationService and DeletionService. Each service sets the boundary of one database transaction. The routers only convert the HTTP form into Pydantic models and turn error codes into the `Problem` body in the contract. Identifiers are generated on the application side with the `uuid.uuid7()` function of Python 3.14. The `uuidv7()` function of PostgreSQL 18 is an equivalent option. Because these identifiers are ordered by time, they give locality in the index of the history list. In production, Uvicorn runs as a single asynchronous (async) process on internal port 8000.

### 5.2 The life of a request

A clip request is the best example of the order in which ownership and the evidence chain are checked. The user presses the D1 button of the +220 ms finding. The browser sends this request: `GET /api/v1/attempts/D1/clip/audio?analysisId=A2&findingId=B1&source=attempt` with `Range: bytes=0-65535`. The request passes through the following steps.

1. Caddy terminates TLS, applies the rate limit and headers, and forwards the request to `api:8000`.
2. The middleware assigns a request ID and looks up the SHA-256 digest of the `__Host-vocalscope_session` cookie in the `sessions` table. If there is no session, or it is revoked or expired, it returns 401.
3. ClipService takes the owner from the session. No user ID coming from the client is used. It verifies that D1 belongs to this owner and is not deleted. If not, it returns 404. A resource belonging to someone else and a non-existent resource get the same response.
4. The evidence chain is resolved: finding B1, its measurement, the evidence window, analysis version A2 and D1. If a link of the chain is missing, it returns 404 (VER-01). The interval is found as [24000, 24800).
5. The interval is converted to a sample position. In a 48 kHz mono 16-bit file, 24,000 ms is sample 1,152,000, and after the 44-byte header it is byte 2,304,000. If the end is 24,800 ms, it is byte 2,380,800.
6. ObjectStore asks Garage for only this byte range with an S3 Range read. The API generates a new 44-byte WAV header for the clip and returns the first requested 65,536 bytes of the virtual clip file.
7. The response carries `206 Partial Content`, `Content-Range`, `Accept-Ranges: bytes` and `Cache-Control: no-store`. For the next Range chunk, steps 2–6 run again.

This order prevents the audio of another attempt in the same second, or of a new analysis version, from being opened (03, TK-05). A reference clip is requested with `source=reference`. In this case, step 4 additionally verifies the R1 version used by A2 and the [40000, 40800) interval of R1. So that a clip coming from an MP3 source does not shift time, the worker, during reference preparation, writes a mono PCM playback copy next to the original file. Reference clips are read from this copy with the same byte calculation.

### 5.3 Identity and session

An account is opened with an e-mail address and a password. `POST /accounts` returns 202 in every case. It cannot be understood from the response whether the e-mail address is registered. The password is hashed as Argon2id with argon2-cffi. The library's RFC 9106 low-memory profile is used: 3 passes, 64 MiB of memory and 4 threads. If the login is successful, the server generates a random 32-byte token. It writes the token to the `__Host-vocalscope_session` cookie with `HttpOnly`, `Secure`, `SameSite=Lax` and `Path=/`. In the database only the SHA-256 digest of the token is kept. The session ends after 7 days of inactivity or an absolute period of 30 days. Logout and a password change revoke the session row. JWT was not chosen for this reason: a session that can be revoked instantly on the server directly meets the “access closes when the session ends” condition of VER-03.

On every state-changing request, including account creation and login, the `Origin` header is compared with the domain name. If it does not match, 403 `origin_rejected` is returned. `SameSite=Lax` is the second layer of this check. The rate limit is applied in two places. Caddy, with the `caddy-ratelimit` plug-in, limits account creation and login requests to 10 per minute per IP. This plug-in is not in the standard Caddy image. For this reason a custom image is built with `xcaddy` and pinned by its digest. The application, for its part, limits failed logins to 5 attempts per 15 minutes per e-mail and IP pair. Because the API runs in a single process, the in-memory counter is exact. If a second process is added, the counter is moved to PostgreSQL. There is no account lockout, so that someone else cannot lock an account by trying wrong passwords. When the limit is exceeded, 429 and `Retry-After` are returned. Because there is no password reset e-mail, in the first version reset is done only with the `vocalscope-admin reset-password` administrator command.

### 5.4 Lock order, idempotency key and upload

So that concurrent transactions do not deadlock, all write operations lock rows in the same order: first the account, then the attempt, then the analysis. If a reference source is needed, it is locked after the attempt and before the analysis. DeletionService and the worker's publish transaction follow this order. If deletion completes first, the worker finds the attempt deleted during publication and discards the result. If publication completes first, deletion removes this result from access as well. In both cases the user does not see the result of a deleted attempt (KAB-17).

The idempotency key is stored in the `idempotency_records` table with the owner, operation, scope and key as a four-part identity. For an attempt, the request digest is computed from the SHA-256 digest of the audio bytes and the normalised fields. The multipart boundary and the file name do not enter the digest. The first request inserts the row. The second request with the same key finds the row under a lock. If the digest is the same, the first attempt ID is returned with 200. If the digest is different, 409 `idempotency_conflict` is returned. The upload path also follows this rule. The body is written as a stream to the `tmp-uploads` bucket, and the digest is computed at the same time. Then the WAV header, the duration and decodability are verified. The object is copied under `attempt-audio` with a unique key. The attempt, the audio row and the idempotency key record are committed in a single database transaction. If the operation is interrupted, the unlinked temporary object is deleted by the hourly maintenance loop in the worker container. Garage's one-day expiry rule for `tmp-uploads` is also a second safeguard.

### 5.5 Contract-first flow

The service contract comes before the code. The [OpenAPI contract](tasarim/sozlesmeler/openapi.yaml) defines 14 paths and 20 operations, including account and session operations, and contains 43 schemas. The server path is `/api/v1`. Figure 5 shows the path of an API change through four lanes: contract, web, API and the CI gate. A change always starts in the `contracts/openapi.yaml` file. Spectral checks that every operation has an `operationId`, an example and a `Problem` error body. In the web lane, openapi-typescript generates the types and `tsc` compiles the client. In the API lane, the output of `app.openapi()` of the FastAPI application is exported. oasdiff makes two comparisons. The first looks for a breaking difference between main and the contract in the PR. The second looks for a difference between the contract and the schema the application produces. Finally, Schemathesis sends requests derived from the contract to the running API. A response outside the schema turns the gate red.

![Activity flow in which a contract change is merged after passing the Spectral, type generation, oasdiff and Schemathesis gates](mimari/sekiller/A05.svg)

Figure 5. Contract-first API workflow

The versioning rule at the bottom right of Figure 5 keeps the contract long-lived. Within `/api/v1`, no field is removed and no optional field is made mandatory. A breaking change can come only through the `/api/v2` path. For example, adding a new `durationMs` field to the history list is compatible, and oasdiff lets it pass. Renaming the existing `state` field is breaking, and the PR cannot be merged. A squash merge is not done unless all the gates are green. At the first implementation commit, the contract files in the [System Design Report](03-sistem-tasarimi.md) are moved to the `contracts/` folder at the repository root and become the single source. The links in the design report are updated in the same commit.

## 6. Analysis worker

### 6.1 Pipeline

The upper part of Figure 6 shows the six steps the production worker follows for each job, and the lower part shows the offline evaluation set-up. The steps are numbered from left to right and from top to bottom. The worker first takes the job (1) and decodes the audio with ffmpeg to mono PCM, 16 kHz and a 10 ms grid (2). Then it computes the pitch of its own recording with pYIN (3a), and the pauses and rate of the speech with the VAD and the syllable kernel (4). The vocal melody of the reference (3b) is not recomputed in the analysis job. RMVPE runs once in the reference-preparation job and writes the melody to the `reference_track_segments` table. The analysis job only reads this ready melody. It applies the key and octave shift and aligns the passage at the same local speed with two independent anchors (5). The examined transition is kept outside these anchors, so that a delay such as +220 ms is not erased during alignment (03, TK-04). Finally, it publishes the evidence in a single transaction (6). The SourceSeparator box is optional, with the multiplicity “0..1”. htdemucs is only tried as a candidate in the evaluation.

![Analysis worker steps of taking a job from the queue, decoding, pitch, pauses, alignment and single-transaction publication, and the evaluation set-up that runs the same pipeline on labelled sets](mimari/sekiller/A06.svg)

Figure 6. Analysis worker and evaluation set-up

A concrete job goes as follows. The user requests an analysis for D1 with key −2 semitones and reference R1. The API writes analysis version A2 and the reference branch in the `pending` state and returns 202. The worker takes A2 and reads the D1 audio from Garage. pYIN finds the transition to the second note at 24,220 ms. The melody of R1, extracted with RMVPE during preparation and read from the `reference_track_segments` table, moves to the second note at 40,000 ms. If the target is 440 Hz, a −2 semitone shift gives 440 × 2^(−2/12) ≈ 392 Hz. The alignment links the expected entry of D1 at 24,000 ms to 40,000 ms of R1, and the transition difference comes out as +220 ms. The worker writes the evidence window, the `transition_delay` measurement and the finding, and sets A2 to `ready`. All these writes are a single transaction.

### 6.2 Queue, lease and upper time limit

The worker claims the analysis row and, if there is one, the reference-branch row (`analysis_reference_inputs`) in the same transaction and with the same lease token. The claim query picks the oldest pending job or job with an expired lease using `SKIP LOCKED`. This way two workers move on to different jobs without waiting for the same row.

```sql
WITH next AS (
  SELECT id FROM analyses
  WHERE (state = 'pending'
         OR (state = 'processing' AND lease_until < now()))
    AND queued_at > now() - make_interval(mins => :max_age_min)
  ORDER BY queued_at
  FOR UPDATE SKIP LOCKED
  LIMIT 1
)
UPDATE analyses a
SET state = 'processing',
    lease_token = :token,
    lease_until = now() + interval '60 seconds'
FROM next WHERE a.id = next.id
RETURNING a.id, a.attempt_id;
-- In the same transaction: the analysis_reference_inputs row is leased with the same :token.
```

The lease is 60 seconds. Every 20 seconds the worker sends a heartbeat (a lease renewal signal): it extends `lease_until` on the condition that `lease_token` matches. If the extension affects zero rows, someone else has taken over the job and the worker abandons the computation. If a worker crashes, the lease expires within 60 seconds at most. A `processing` row whose lease has expired does not return to the `pending` state. Another worker claims it again directly with a new token ([data dictionary](tasarim/sozlesmeler/veri-sozlugu.md)). A late publication from the old worker is discarded at the token check and the `publish_discards_total` counter increases. There is no attempt counter. The final limit of a job is the `ANALYSIS_MAX_AGE` application setting. The default value is 30 minutes, measured from the `queued_at` moment. The claim query does not take a job whose time has run out. The state of these jobs is closed by the hourly maintenance loop in the worker container.

```sql
UPDATE analyses
SET state = 'failed', error_code = 'processing_timed_out', finished_at = now()
WHERE state IN ('pending', 'processing')
  AND queued_at <= now() - :max_age;
-- The same sweep also applies to the reference branches (using the analysis's queued_at value)
-- and to the reference_versions rows.
```

The state of a job whose time has run out becomes `failed`, with the error code `processing_timed_out`. This code is defined in the contract. A temporary processing error (for example, a momentary loss of access to Garage) puts the job back into the `pending` state if the upper limit has not passed. A permanent error sets the job directly to `failed`. A file that cannot be decoded is an example, and it ends with the code `audio_unreadable`.

The publish transaction follows the lock order in 5.4: account, attempt, analysis. Before publication, it checks the lease token, the lease period, that the attempt is not deleted and, if there is a reference branch, that the reference version is still accessible. The state of each branch is published separately. If a private reference is deleted during the analysis, the reference branch ends with `failed` and the code `reference_unavailable`. The attempt's own pitch, pause and rate results are still published (FR-04, VER-04). “Withdrawn” is not a stored state. Results that depend on a deleted reference are filtered out in read queries. From the user's point of view, the result is this: the person who deletes R1 can no longer see the +220 ms comparison of D1, but can still open D1's own audio and its own pitch measurements.

### 6.3 Measurement methods and licences

Table 3 gives the use of each analysis library in the worker, its licence and which acceptance scenario will verify the method. The licence column is kept to show that the components going into the production image contain no strong copyleft licence. The use of a GPL-licensed tool is limited to offline comparison.

Table 3. Analysis libraries, their licences and the acceptances that verify them

| Library | Use | Licence | Verifying acceptance |
| --- | --- | --- | --- |
| ffmpeg ≥ 8 | Decoding WAV and MP3, downsampling to 16 kHz, playback copy | LGPL/GPL (depends on the build) | KAB-04 |
| librosa 1.0 (pYIN) | Pitch of the person's own recording and voicing probability | ISC | KAB-05, KAB-11, KAB-12 |
| RMVPE (onnxruntime 1.32) | Vocal melody from an instrumental mix during reference preparation (once) | Code Apache-2.0, weights MIT | KAB-04, KAB-11, KAB-13 |
| Silero VAD 6 (ONNX) | Voiced regions and pauses in speech | MIT | KAB-12, KAB-13 |
| Syllable kernel (own code) | Syllable rate based on the de Jong–Wempe method | Project licence | KAB-12 |
| pitchy 4.1 (browser) | McLeod pitch in the live trace | MIT | KAB-03 |
| htdemucs (Demucs 4.1) | Source separation, evaluation candidate only | Code MIT, weights unclear | KAB-11, KAB-13 |
| torchcrepe | Fallback candidate if pYIN falls short | MIT | KAB-11 |
| mir_eval 0.8 | Pitch accuracy and coverage metrics | MIT | KAB-11, KAB-13 |
| praat-parselmouth | Offline reference comparison only | GPL-3.0 | KAB-12 (auxiliary) |

Two licence notes in Table 3 affect the release decision. The RMVPE weights have a distribution labelled MIT ([RMVPE](https://github.com/Dream-High/RMVPE)), but the source of the training data is not documented. This note is written, together with the model card, into the `eval/` report. The original Demucs repository was archived and maintenance moved to the `adefossez/demucs` repository. The README states that the weights were trained on a research-purpose data set ([Demucs](https://github.com/adefossez/demucs)). For this reason htdemucs is not taken onto the default path. It remains an evaluation candidate in the course project. praat-parselmouth is GPL-3.0 ([licence file](https://github.com/YannickJadoul/Parselmouth/blob/master/LICENSE)). It is found only in the `eval` dependency group and does not go into the production image. The ffmpeg distribution package may have been built with GPL options. Because the images are kept private on GHCR and run only on the server, this does not count as distribution. If the images are made public, the move is to an LGPL build. The ONNX variant of Silero VAD does not require PyTorch ([Silero VAD](https://github.com/snakers4/silero-vad)). For this reason there is no PyTorch in the production image, and the models run with onnxruntime on the CPU.

### 6.4 Processor version and evaluation set-up

Every analysis version carries the version of the processor that produced it. This value is produced under the name `processor_version` and is written to the `method_version` column in the schema. The value consists of the worker package version and the SHA-256 digest of the model files used. For example, `worker-0.4.0+pyin-librosa-1.0.1+rmvpe-9f2c41d0`. Re-analysing the same audio with a new processor opens a new analysis version under the same attempt (VER-02). The finding of the old version can still be opened with its own measurement. The trend calculation compares only measurements computed with the same definition (FR-09).

The evaluation set-up is in the `eval/` folder and runs the same pipeline as production on labelled sets. The set manifest carries the digest of each file, its sampling rate, its clip boundaries, its permission of use and the set version. The closed acceptance set is separated by person and work identity. The same singer or song cannot be in both the development and the acceptance sets ([Work Plan, test layout](02-dogrulama-ve-is-plani.md)). Pitch accuracy and coverage are computed with the melody metrics of mir_eval at a 50-cent tolerance and a 10 ms grid ([mir_eval melody](https://mir-eval.readthedocs.io/stable/api/melody.html)). The wrong-pitch rate in the negative groups is reported separately for silence, instrument only and indistinguishable vocals. The pause matching is our own code. It maximises the one-to-one matches in which both ends are within ±150 ms, and in a tie it minimises the total end error. The report is written to the `eval/reports/<processor_version>.json` file. A processor version is taken into production only if it passes the KAB-11, KAB-12 and KAB-13 thresholds on the closed set. For example, if the ≤50 cent rate stays below 90% on clean vocals or below 80% on instrumental vocals, the version is not released.

## 7. Data and storage

### 7.1 PostgreSQL 18, roles and migrations

The [relational schema](tasarim/sozlesmeler/veri-modeli.sql) consists of 18 tables and exceeds the condition of at least ten tables in KST-01. The keys, the multiplicities and the reasons for the indexes are in the [data dictionary](tasarim/sozlesmeler/veri-sozlugu.md). The application connects to the database with three separate roles. `vs_migrate` is the owner of the schema and is used only in the migration job. `vs_api` has read and write authority on the tables and cannot create tables. `vs_worker` reads the attempt and reference rows, updates the queue fields and inserts into the evidence tables. In the account table it sees only the `id` column (`GRANT SELECT (id), UPDATE (id)`), because the publish transaction starts its locks from the account row; `email`, `password_hash` and `sessions` are closed to it. This way, even if there is a hole in the worker, the password digests cannot be reached. Connections are made with psycopg 3 and SQLAlchemy 2.1. The connection pool is limited to 10 connections per API process.

Migrations are managed with Alembic. The base migration embeds the content of the `veri-modeli.sql` file at the first implementation commit into the migration file. This way, even if the contract file changes later, the base migration does not change. Every later schema change comes in the same PR as both a new migration and the contract file. CI compares the schema built with the migration chain and the schema built from the contract file through the `pg_dump --schema-only` output. The difference must be zero.

```sh
# Creating the base migration (once)
uv run alembic revision --rev-id 0001 -m "taban sema"
#  -> veri-modeli.sql is embedded into migrations/versions/0001_taban_sema.py
# The migration job that runs in every environment before deployment
uv run alembic upgrade head
# CI migration gate: forward, back and forward again on an empty PostgreSQL 18
uv run alembic upgrade head && uv run alembic downgrade base && uv run alembic upgrade head
```

In production, migrations follow the expand-contract rule. A new column is first added with empty values, the application starts writing the new column, and the old column is removed only in a later version. This rule ensures that, in the automatic rollback described in Section 11, the previous image can run with the new schema.

### 7.2 Garage buckets

Garage holds three private buckets. `attempt-audio` holds the original WAV files of attempts, `reference-audio` holds the original files and playback copies of user references, and `tmp-uploads` holds unverified uploads. The object key is an unguessable UUIDv7 and contains no user name or file name. The API and the worker connect with separate access keys. Each key is authorised only for the buckets it needs. The S3 port (3900) is only on the internal network, and no bucket is open to public web access. The browser never connects directly to Garage. For this reason signed URLs are not generated either. Every byte flows through the API, passing the ownership check in 5.2. The cost of this is that audio traffic passes through the API process. At the user count of the first version this load is small. Clips are generally shorter than 1 MB.

### 7.3 Backup, restore and the deletion ledger

Figure 7 shows three lanes together. The top lane is the backup flow. PostgreSQL, Garage and DeletionService are on the left. Their data goes, through pgBackRest, restic and the deletion ledger, to the three folders of the Storage Box on the right. The middle lane gives the hours after a deletion confirmation on a timeline from 0 to 30 days. The bottom lane is the five-step restore drill.

![Flow in which the PostgreSQL and Garage backups go encrypted to the remote store, the deletion ledger is kept outside the backup set, and on restore the ledger is replayed before access](mimari/sekiller/A07.svg)

Figure 7. Backup, restore and the deletion ledger

The schedule is as follows. pgBackRest archives the WAL records continuously and `archive_timeout` is 60 seconds. For this reason the data-loss window is at most one minute. A full backup is taken every Sunday at 02:30, and a differential backup on the other days at 02:30. Retention is `retention-full-type=time` and 21 days. This setting ensures that one can return to any moment in the last 21 days. For this, the newest full backup older than 21 days is also kept, so the oldest backup lives at most 28 days (limit 30 days). restic runs every day at 03:30. First a metadata snapshot of Garage is taken, then the metadata and data blocks are backed up. Then `forget --keep-within 28d --prune` deletes the old snapshots. Both repositories are encrypted on the client side with AES-256. The encryption keys are not kept in the same place as the backups. The target is the Hetzner Storage Box BX11, reached over SFTP on port 23 ([Storage Box](https://www.hetzner.com/storage/storage-box/)). The folders are named `/pgbackrest`, `/restic` and `/ledger`. The scheduler in the backup job container is supercronic.

The deletion ledger is an append-only file named `deletion-ledger.jsonl`. The ledger lives in the `ledger` volume attached to the `api` container. Before committing a deletion, DeletionService in the API appends a line to the ledger and writes the file to disk with fsync. The line contains only the resource type, the resource ID and the time. It contains no audio, text or e-mail. The reason for this order is as follows. A deletion that was written to the ledger but could not be committed causes a deletion the user had already requested to be repeated on restore. This is harmless. The reverse, that is, a deletion that was committed but did not enter the ledger, would bring a deleted record back when returning from an old backup. The `backup` container reads the same volume and appends the new lines to the remote copy. If sending fails, it retries every minute. If the delay exceeds 5 minutes, a warning is given.

### 7.4 How are the deletion times met?

The two times of VER-04 are met by different mechanisms. When the user confirms deleting D3 (t0), access is cut in the same transaction. A `deletion_tombstones` row and a ledger line are written, and the summaries that depend on D3 become invalid. `active_due_at` = `requested_at` + 24 hours is written to the deletion record. The hourly maintenance loop in the worker container clears all deletion records whose `active_erased_at` field is empty, without waiting for the deadline. It deletes the Garage object and the derived rows of D3 and writes the `active_erased_at` field. Because the loop runs once an hour, the active copy is deleted in about one hour at the latest. `active_due_at` is only a warning threshold: a record that has passed this time and is still not cleared produces a warning. For backups, D3 stays in the encrypted backup until the last backup copy that contains it expires, but it cannot be reached from any user path. Because the oldest backup lives at most 28 days, this period is below the 30-day limit. After each retention round, the backup job reads the start time of the oldest remaining backup. It fills the `backup_erased_at` field of the records deleted before this time. The backup evidence of KAB-17 is the record in which this field is filled. This record is created about 28 days after the deletion. Until that day the acceptance stays open.

### 7.5 Restore drill

The restore is drilled once a month and also at U24. The steps follow the order in the bottom lane of Figure 7.

1. A separate compose project is set up on an isolated network. External traffic and the Anthropic connection are closed.
2. The database is restored with `pgbackrest restore` and the Garage data with `restic restore`.
3. The deletion ledger is replayed from the lines after the backup moment. Deleted resources are deleted again, and the affected summaries become invalid.
4. Verification is done. Table counts are compared. For every ID in the ledger, the API returns 404. A sample clip is opened and the KAB-17 evidence steps are applied.
5. Only after this is the Caddy routing opened. The time and the result are written to the restore record under `docs/runbooks/`.

The goal of the drill is to be able to bring up production on a new VPS within 4 hours in case of losing a machine. This time is measured in the first drill and, if necessary, the steps are shortened.

## 8. Deployment and environments

### 8.1 Compose topology on a single VPS

Figure 8 shows the production machine in the UML deployment view. The outer box is the Hetzner Cloud CPX42 device. The row just below it gives the firewall rules. Inside, the containers of the `vocalscope` compose project are divided into networks. The `edge` network contains Caddy, the API and Grafana. Caddy forwards `ops.<domain-name>` requests to Grafana over this network. The `internal` network contains the API, the worker, PostgreSQL, Garage, the backup job and the monitoring stack in the `ops` profile. The `internal` network is defined with `internal: true`, that is, there is no outbound exit from this network. `backup` and `grafana` are also connected to the externally open `egress` network; the other containers have no outbound exit, and `api` is connected to the `egress` network only for the Anthropic call. Figure 8 draws this third network as a red line. `egress` publishes no ports and is only for outbound exit: backups going to the Storage Box over SFTP, the explanation request going to the Anthropic API over HTTPS and alerts going to the team chat pass through this network. The staging project also has the same three networks: `stg_edge`, `stg_internal` and `stg_egress`. Only Caddy's ports 80 and 443 are published to the outside. PostgreSQL's port 5432 and Garage's port 3900 are not published. The bottom band of the figure summarises the staging project on the same machine.

![Caddy, API, worker, PostgreSQL, Garage, backup and monitoring containers divided into edge and internal networks on a single Hetzner VPS, and a separate staging project](mimari/sekiller/A08.svg)

Figure 8. Docker Compose topology: single VPS

Every container in Figure 8 has a health check. For the API this is the `GET /healthz` endpoint. This endpoint is open only on the internal network and is not in the contract, because it is not an operation aimed at the user. For PostgreSQL `pg_isready` is used, and for Garage the health endpoint on port 3903. The worker is considered unhealthy if its last lease extension or idle-wait record is older than 60 seconds. The `migrate` container runs once from the API image and executes the `alembic upgrade head` command. The API and the worker do not start until `migrate` finishes successfully. The containers run with uid 10001, without root and with a read-only root file system. The short excerpt below shows the main lines of the worker definition.

```yaml
services:
  worker:
    image: ghcr.io/${GH_ORG}/vocalscope-worker@${WORKER_DIGEST}
    command: ["vocalscope-worker", "--concurrency", "2"]
    user: "10001:10001"
    read_only: true
    tmpfs: ["/tmp:size=512m"]
    env_file: [/run/vocalscope/production.env]   # decrypted to tmpfs with sops -d
    networks: [internal]
    depends_on:
      migrate: {condition: service_completed_successfully}
      postgres: {condition: service_healthy}
    deploy:
      resources:
        limits: {cpus: "4", memory: 6g}
    healthcheck:
      test: ["CMD", "vocalscope-worker", "healthcheck", "--max-age", "60"]
networks:
  edge: {}
  internal: {internal: true}
  egress: {}   # only api, backup and grafana connect
```

The resource limits share the machine's 8 vCPUs and 16 GB of memory. The production worker is limited to 4 CPUs and 6 GB and runs at most two jobs at the same time. The staging worker gets 1 CPU and 2 GB. The remaining resources are for the API, the database, Garage and the monitoring stack. The volumes are named Docker volumes. In production, `caddy_data`, `web_dist`, `pg_data`, `garage_meta`, `garage_data`, `ledger`, `prom_data` (15 days) and `loki_data` (14 days) are used. The staging volumes are named `stg_pg_data` and `stg_garage_data`. It is a known behaviour that Docker's published ports bypass UFW rules ([Docker and the Ubuntu firewall](https://docs.docker.com/engine/install/ubuntu/)). For this reason only Caddy publishes ports. In addition, the same rules are repeated in Hetzner's cloud firewall.

### 8.2 Environments and the promotion path

Table 4 lists the four permanent environments and the temporary environment set up for the restore drill, with their purpose, their trigger and the data they use. The basic rule between environments is this: CI builds an image once, and staging and production pull the same digest and do not rebuild.

Table 4. Environments

| Environment | Purpose | Trigger | Data |
| --- | --- | --- | --- |
| Local | Development, debugging | Developer | Seed data. Anthropic off, `LocalTemplate` |
| CI (temporary) | Gates on every PR | PR opened or updated | A fresh `postgres:18` and synthetic data on every run |
| Staging | Smoke test after merge | Merge into main | Synthetic data only, a separate Anthropic test key |
| Production | Real users | `v*` tag and the other member's approval | Real user data |
| Isolated restore | Drill (7.5) | Once a month and U24 | Data returned from backup, external traffic closed |

Figure 9 shows the same path from left to right with four boxes. The arrows below the boxes tell the trigger: `git push` and PR, merge into main, the `v*` tag and approval. The middle band shows the immutable image digest, and the bottom band shows how configuration and secrets are carried. Non-secret settings are in the `infra/env/<environment>.env` file. The domain name, limits and feature flags such as `EXPLANATION_PROVIDER` are kept here. Secrets are encrypted with SOPS and age in the `infra/secrets/<environment>.sops.yaml` file. Each environment has a separate age key. The deployment script decrypts the file to tmpfs with `sops -d` and gives it to compose. Secrets do not enter the image or the log. For example, when the production database password changes, only the encrypted file is updated and the image is not rebuilt.

![Environments in which the same image digest is promoted from local to CI, to staging and, with approval, to production, and the encrypted configuration path](mimari/sekiller/A09.svg)

Figure 9. Environments and the promotion path

The same configuration schema is validated in every environment with pydantic-settings. A missing or extra key does not let the application start. This way, a setting tried in staging being written under a wrong name in production is caught at deployment time. The production age key is kept only on the VPS and in the password managers of the two team members.

### 8.3 Domain name, DNS and TLS

The domain name has the `.app` extension. This whole top-level domain is on the browsers' HSTS preload list. That is, every `.app` address opens in the browser only over HTTPS ([.app registry](https://www.registry.google/domains/app/)). This feature also fits with microphone permission being given only in a secure context. The example name is `vocalscope.app`. Its availability is verified at the moment of purchase. The annual fee is about 12–20 US dollars, depending on the registrar. Three names are used: `<domain-name>`, `staging.<domain-name>` and `ops.<domain-name>`. Grafana is behind the `ops` name and login is mandatory. In DNS, the A and AAAA records point to the VPS address. The CAA record allows only Let's Encrypt to issue certificates (`0 issue "letsencrypt.org"`). If the registrar supports it, DNSSEC is turned on. Caddy obtains and renews the certificate itself with ACME. The certificate state is also checked separately by a monitor outside the VPS. The evidence for KAB-25 is a recording and review made from this domain name in an independent browser session.

### 8.4 Host hardening

Ubuntu 26.04 LTS receives security updates with standard support until 2031 ([Ubuntu 26.04 announcement](https://lists.ubuntu.com/archives/ubuntu-announce/2026-April/000323.html)). Security updates are applied automatically with `unattended-upgrades`. When a kernel needs a restart, it is done manually in the maintenance window. SSH is open only with keys, and password login and root login are closed. fail2ban blocks SSH attempts. UFW allows only ports 22/tcp, 80/tcp and 443/tcp+udp. Deployment is done only with a `deploy` user who is a member of the Docker group. Membership of the Docker group is, in practice, close to root authority. For this reason the deployment key is stored only in GitHub's `production` environment and is used only in the approved deployment job.

### 8.5 Capacity note

The 16 GB of memory of the CPX42 comfortably carries two concurrent worker jobs (each a few hundred MB for the ONNX model and one minute of audio) together with PostgreSQL, Garage and the monitoring stack. The disk size is the NVMe space offered by the plan and is recorded at the time of purchase. Because a one-minute attempt is 5.8 MB, 100 GB corresponds to about 17,000 minutes of recording. A warning is given when disk usage exceeds 80%. The whole monthly cost is in the cost table in Section 14.

## 9. Security and privacy

### 9.1 Layered defence

Figure 10 shows the defence in six layers: the edge, the application, the data, the host, the supply chain and the external language model boundary. Each box lists the layer's own checks. The reading note under the figure is important: one layer does not replace another. For example, even if Caddy's rate limit is exceeded, the application re-checks ownership on every request. Even if the application writes a faulty query, the `vs_worker` role cannot read the account table.

![Security checks applied separately in the layers of edge, application, data, host, supply chain and external language model](mimari/sekiller/A10.svg)

Figure 10. Security layers

The headers of the edge layer are defined in the Caddy configuration. The excerpt below shows the main lines. `microphone=(self)` opens the microphone only to the application's own origin. The CSP allows scripts and connections to be loaded only from the same origin. Because the AudioWorklet module is also loaded from the same origin, no extra permission is needed. A rate limit is applied to the account creation and login endpoints, and a body limit to the attempt upload endpoint.

```caddyfile
{
	order rate_limit before basic_auth
}
{$SITE_DOMAIN} {
	header {
		Strict-Transport-Security "max-age=31536000; includeSubDomains; preload"
		Content-Security-Policy "default-src 'self'; img-src 'self' data: blob:; media-src 'self' blob:; worker-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'"
		Permissions-Policy "microphone=(self), camera=(), geolocation=()"
		X-Content-Type-Options "nosniff"
		Referrer-Policy "no-referrer"
		-Server
	}
	request_body /api/v1/attempts* {
		max_size 64MB
	}
	rate_limit {
		zone auth {
			match {
				method POST
				path /api/v1/accounts /api/v1/session
			}
			key {remote_host}
			events 10
			window 1m
		}
	}
	handle /api/v1/* {
		reverse_proxy api:8000
	}
	handle {
		root * /srv/web
		try_files {path} /index.html
		file_server
	}
}
```

### 9.2 Threat summary

Table 5 gives the most important threats by STRIDE class, with a product-specific example, the countermeasure and the acceptance scenario that tests the countermeasure. For example, the information disclosure row is a second account trying to open D1's clip link. This case is tested in KAB-16.

Table 5. STRIDE threat summary

| Threat | Example | Countermeasure | Acceptance |
| --- | --- | --- | --- |
| Spoofing | Opening someone else's history with a stolen cookie | `__Host-` and `HttpOnly` cookie, digest on the server, 7/30-day limits, revocation at logout | KAB-16 |
| Spoofing | Password guessing attack | Argon2id, rate limits in Caddy and the application, no lockout | KAB-16 |
| Tampering | Sending different audio with the same idempotency key | Request digest, 409 conflict, uniqueness constraint | KAB-02 |
| Tampering | A modified CI action | Full commit SHA, cosign signature, Trivy scan | CI workflow record |
| Repudiation | A “I did not delete it” objection, or a deleted record returning from backup | Deletion trace, append-only ledger | KAB-17 |
| Information disclosure | Opening another account's clip by a direct link | Ownership on every request and Range chunk, 404, `no-store` | KAB-06, KAB-16 |
| Information disclosure | Identity or audio going to the external language model | Allow-list, flag off by default, field check | KAB-19 |
| Denial of service | A very large upload or heavy analysis requests | 64 MB body limit, 10-minute duration, queue and worker limits | KAB-18 |
| Elevation of privilege | Reaching account data through a hole in the worker | Separate database roles, non-root container, internal network | KAB-16 |

The second of the tampering rows in Table 5 rests on an incident that took place in 2026. In March 2026, Trivy's release credentials were stolen and most of the `trivy-action` tags were redirected to code that steals credentials ([GHSA-69fq-xp46-6x23](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)). For this reason, an action pinned by tag is not safe. All actions are pinned by the full commit SHA, and Dependabot proposes their updates. The evidence for this countermeasure is the CI workflow record.

### 9.3 Personal data and KVKK

A voice recording is personal data. The product does not identify a person from their voice and does not use the voice for authentication. The data collected is minimised: e-mail, password digest, attempts, references, analysis results and session records. No name, phone number or location is requested. The account creation screen has a privacy notice. The text explains which data is processed and why, the retention period (until the user deletes it, and at most 30 days in backups) and the deletion path. Hosting is in Finland. In terms of Turkish legislation, this means that personal data is transferred abroad. The privacy notice states this clearly. The legal basis of the transfer will be clarified with an adviser before real users are accepted. This point is tracked as an open decision in Section 15. In acceptance and participant sessions, only permitted and synthetic audio is used.

### 9.4 External language model boundary

The external explanation is off by default. When `EXPLANATION_PROVIDER=anthropic` is set, ExplanationService first builds an allow-list message from the local measurement. The form of the message follows the shape in the data dictionary: `{"goalCode":"note_transition","transitionDelay":{"value":220,"unit":"ms"}}`. Apart from the goal code, the name of the measurement field, the signed value and the fixed unit, there are no fields. Audio, file name, user or recording ID, timestamp, clip link, free goal text and song lyrics do not enter the message (SRV-02). If a field outside the allow-list is attempted to be added to the message, the request is rejected before it is sent. The Anthropic Python SDK calls the `claude-opus-5-5` model. Effort is given as `low` with `output_config.effort`. This model does not allow thinking to be turned off, so the lowest cost is achieved with low effort. `max_tokens` is limited to 1024. The response format is bound to a JSON schema with `output_config.format`, and the SDK's `client.messages.parse()` helper parses the response into a Pydantic model ([structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)).

The structured output schema cannot carry a numeric range constraint. For this reason the check of goal code, measurement field, value, unit and direction is done in the server code. If the returned value is not the same as the local value, if the sign is reversed, if the unit is not `ms`, or if the text contains a number that is not allowed or an instruction to work, the response is discarded. The text of the selected interval (“24.00–24.80 s”) is always added on the server. This way the evidence link is built by the product, not by the external service. `max_retries=0` is given in the SDK, that is, the SDK does not retry on its own. Because the SDK's time limit works separately for each attempt, ExplanationService also applies a total upper limit of 4 seconds. If the `stop_reason` value is `refusal` or `max_tokens`, if the time runs out or if the service returns an error, the user is shown the sentence of the local template. The state of the explanation returns with the contract value `local`, `verified_external`, `insufficient` or `unavailable`. Automatic switching to another model is not used. In the case of a refusal too, the local template is sufficient, and the data going outside stays limited to a single provider.

Anthropic's API documentation states that commercial API inputs and outputs are not used for model training by default. The retention period depends on Anthropic's data retention policy. According to the documentation, content flagged for abuse review can be kept longer. Zero data retention is provided only with a separate agreement ([API and data retention](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention), [retention of organisation data](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data)). Because the message sent contains no identity, the retention period creates no data that can be linked to a person. Even so, the privacy notice names the external service and the fields that go out. The API key comes only to the API container, from the encrypted secrets file. Staging uses a separate key with a low spending limit.

### 9.5 Accepted risk: disk encryption

The host's disks have no separate encryption layer. This is a risk that has been accepted knowingly. Someone with physical access to the disk on the provider's side can read the database and audio files. Backups, however, are encrypted on the client side with AES-256. For this reason someone who reaches the remote store cannot read the data. Full-disk encryption with LUKS requires key entry at boot and a remote unlock set-up, so it was left outside the first version. It is tracked in the risk table in Section 14 as a later improvement.

## 10. Observability and operations

Figure 11 shows the flow of metrics and logs from the sources to the dashboards and alerts. On the left there are five sources: the API, the worker, Caddy, Garage and the exporters. Logs go through stdout to Alloy and from there to Loki. Metrics are scraped by Prometheus every 15 seconds. Grafana queries the two stores and runs the dashboards and alert rules. Uptime Kuma at the top right is outside the VPS and checks the domain name and the certificate from the outside every 60 seconds. The four boxes at the bottom give the basic metrics, the alert rules, the privacy rule and the runbook list.

![Observability flow in which the logs of the API, worker, Caddy and Garage go to Loki through Alloy, their metrics go to Prometheus, Grafana produces alerts and an external monitor checks the domain name](mimari/sekiller/A11.svg)

Figure 11. Observability: metrics, logs and alerts

The API and the worker write JSON logs with structlog. Every line carries `request_id` and `trace_id`. OpenTelemetry Python exposes metrics at the `/metrics` endpoint. A trace store was not set up. Tempo is not used. OpenTelemetry traces are written to the console in development, and a store can be added later. Because Promtail went out of support in March 2026, the log collector is Grafana Alloy ([Promtail](https://grafana.com/docs/loki/latest/send-data/promtail/)). Loki 4.0 is still a candidate release, so 3.7 is used in single-process mode. The basic metrics are as follows.

- `http_request_duration_seconds`: request duration per path template; p95 is monitored on the dashboard.
- `analysis_queue_depth` and the age of the oldest waiting job.
- `lease_takeovers_total` and `publish_discards_total`: the number of lease takeovers and discarded late publications.
- `explanation_fallback_total`: the number of explanations that fell back to the local template.
- `backup_last_success_timestamp_seconds`: the time of the last successful backup.
- `node_filesystem_avail_bytes`: the free space on the disk.

The alert rules are defined with the thresholds in Figure 11. An alert is given if the queue depth is above 20 for 10 minutes, if the 5xx rate exceeds 2% for 5 minutes, if disk usage exceeds 80% and if the last successful backup is older than 26 hours. Uptime Kuma warns when less than 14 days remain until the certificate expires. An alert is also given if the number of lease takeovers rises above the usual level within 15 minutes. This shows that the worker has crashed or hit its memory limit. Alerts go to the team chat channel with a web hook. E-mail is not used. For example, if one night the backup job cannot connect to the Storage Box, the “last successful backup > 26 hours” alert arrives the next day at 04:30. The team opens the “backup old or failed” runbook.

The privacy of the logs is a quality gate. Audio, free text, e-mail and plain identifiers are not written to the log. Identifiers are masked with a shortened digest. Before sending them to Loki, Alloy masks any e-mail-shaped strings that might leak. In the end-to-end tests a synthetic marker e-mail is used, and it is checked that this marker is not found in Loki. The operational evidence of KAB-17 and KAB-25 is kept with dates, versions and anonymous event counts (03, TK-10). Logs are kept for 14 days and metrics for 15 days. The runbooks are under `docs/runbooks/`. Each contains the symptom, the first dashboard to look at, the steps and the closing record.

- **Queue backed up.** Check the rise in lease takeovers and the worker memory, restart the worker and, if necessary, reduce the number of concurrent jobs.
- **Backup old or failed.** Check the Storage Box connection and quota, start the backup manually and check the ledger delay.
- **Disk filling up.** Check the `tmp-uploads` clean-up and the Loki volume, and clean up old images.
- **Certificate not renewed.** Check the ACME error in the Caddy log, and the DNS and CAA records.
- **Anthropic outage.** Set `EXPLANATION_PROVIDER=local`. The product continues with the local template (KAB-20).
- **Restore.** The five steps in 7.5.

## 11. Repository structure, development process and tools

### 11.1 Monorepo

All code, contracts, infrastructure definitions, the evaluation set-up and the reports are versioned together in a single Git repository. Figure 12 shows the folders in six columns, and the two boxes at the bottom give the dependency rule and the tools. `apps/web` is the single-page application. `services/api` and `services/worker` are the two Python processes. `packages/domain-py` is the domain model shared by the two. `contracts/` is the single source of the contract. `infra/` holds the compose, Caddy, backup and monitoring configuration, and `eval/` holds the labelled set manifests and the evaluation reports. The direction of dependency is one-way. For example, `services/worker` uses the domain package but cannot import the `services/api` package. Because the port interfaces are also in the domain package, the worker does not need this. `app/domain` imports no framework. These rules are checked in CI with import-linter. Folder names and code are in English; explanations and reports are written in Turkish.

![Place of the web application, API, worker, shared domain package, contracts, infrastructure, evaluation set-up and reports in a single repository, and the direction of dependency](mimari/sekiller/A12.svg)

Figure 12. Monorepo structure

The web side is managed with a pnpm 12 workspace and the Python side with a uv workspace. The `Makefile` in the root directory offers the frequently used commands under a single name for both ecosystems. For example, `make check` runs lint, type checking and unit tests. The `.devcontainer/` definition gives the two team members the same environment, with Node 26, Python 3.14, ffmpeg and the PostgreSQL client installed, through VS Code Dev Containers. The pre-commit hooks run ruff, formatting and secret scanning before the commit.

### 11.2 Branch and release flow

The flow is trunk-based. In Figure 13, the horizontal line is the protected `main` branch. The short lines above it are feature and fix branches, and the line below it is a hotfix branch. The branch name carries the work item's identifier, for example `feat/IS-02-live-trace`. A branch lives at most two days. A longer piece of work enters main piece by piece behind a feature flag. A PR is merged as a squash with the approval of the other team member and with all CI checks green. The squash title is in the Conventional Commits form, for example `feat(IS-02): canlı iz boşluk nedeni`. Every merge goes to staging. A production release is opened with a `vMAJOR.MINOR.PATCH` tag. In the figure, v0.3.0 and v0.4.0 are regular releases. v0.3.1 is a hotfix that comes from the `hotfix/v0.3.1` branch opened from the v0.3.0 tag, and it is carried back to main. The release notes are produced from the commit titles with git-cliff. Direct push to main, force push and unsigned tags are closed.

![Flow in which short-lived branches merge into the protected main branch by squash, tags go to production, and a hotfix is opened from a tag and carried back to main](mimari/sekiller/A13.svg)

Figure 13. Branch and release flow (trunk-based)

### 11.3 CI/CD pipeline

Figure 14 shows the pipeline in three columns: when a PR is opened, on merge into main and on the `v*` tag. The seven jobs in the PR column run in parallel and all are mandatory status checks: lint, unit, contract, migration, end-to-end, security and image build. The merge gate requires these seven checks to be green and the other member's approval. In the main column, the image is pushed to GHCR and signed with cosign. It is deployed to staging over SSH with the `docker compose pull` and `up -d --wait` commands. Then the Playwright tests labelled `@smoke` run on `staging.<domain-name>`. If the smoke test does not pass, the release tag is not opened. In the tag column, GitHub's `production` environment requires the other team member to give approval. The migration job, deployment with the same digest and a 5-minute health check follow. If the health check fails, the pipeline restarts the previous image digest on its own. Thanks to the expand-contract rule, the old image runs with the new schema.

![Seven parallel quality checks on a PR, image push, staging deployment and smoke test on main, approved production deployment on a tag, and automatic rollback](mimari/sekiller/A14.svg)

Figure 14. CI/CD pipeline and quality gates

The excerpt below shows how the security job calls an action with the full commit SHA. The SHA in the example is a placeholder. The real value is written in the first workflow record, and Dependabot proposes later updates. The version in the comment only informs the reader. The job runs with read-only authority by default.

```yaml
jobs:
  security:
    runs-on: ubuntu-24.04
    permissions: {contents: read}
    steps:
      - uses: actions/checkout@<40-haneli-commit-sha>        # v5
      - uses: aquasecurity/trivy-action@<40-haneli-commit-sha> # v0.36.0
        with:
          scan-type: fs
          severity: HIGH,CRITICAL
          ignore-unfixed: true
          exit-code: "1"
      - run: uv run pip-audit --strict
      - run: pnpm audit --audit-level high
```

### 11.4 Development tools

Table 6 lists the tools used in the development process with their purpose, version principle and licence. The version principle column says where the tool's version is pinned. For example, the version of uv is written with the same value in both the CI workflow and the Dockerfile. This way the same lock file resolution is obtained locally and in CI.

Table 6. Development tools

| Tool | Purpose | Version principle | Licence |
| --- | --- | --- | --- |
| Git, GitHub | Version control, PR, CODEOWNERS | Hosted service | GPL-2.0 / service |
| GitHub Projects | IS-00–IS-08 work board | Hosted service | Service |
| GitHub Actions, GHCR | CI/CD, image registry | Actions by full SHA | Service |
| uv 0.13 | Python package and environment management | Pinned in CI and Dockerfile, `uv.lock` | MIT / Apache-2.0 |
| ruff 0.17 | Python lint and format | `uv.lock` | MIT |
| mypy 2.4 | Python type checking (gate) | `uv.lock` | MIT |
| ty (beta) | Fast type checking, information only | Not a gate | MIT |
| import-linter | Layer dependency rule | `uv.lock` | BSD-2-Clause |
| pytest, Hypothesis | Unit and integration testing | `uv.lock` | MIT / MPL-2.0 |
| Node 26 LTS, pnpm 12 | Web runtime and packages | `packageManager`, `pnpm-lock.yaml` | MIT |
| TypeScript 6.0, typescript-eslint | Web type and lint checking | `pnpm-lock.yaml` | Apache-2.0 / MIT |
| Vitest 5 | Web unit testing | `pnpm-lock.yaml` | MIT |
| Playwright 1.65 | End-to-end and smoke testing | `pnpm-lock.yaml`, browser image by digest | Apache-2.0 |
| axe-core 4.14 | Automated accessibility checking | `pnpm-lock.yaml` | MPL-2.0 |
| Spectral 6 | Contract lint | `pnpm-lock.yaml` | Apache-2.0 |
| oasdiff 1.41 | Breaking contract difference | Binary version pinned in CI | Apache-2.0 |
| Schemathesis 4 | Testing the running API against the contract | `uv.lock` | MIT |
| openapi-typescript, openapi-fetch | Web client types | `pnpm-lock.yaml` | MIT |
| Alembic 1.20 | Database migrations | `uv.lock` | MIT |
| Trivy 0.76, pip-audit, pnpm audit | Vulnerability and dependency scanning | Action SHA, binary verified by digest | Apache-2.0 / MIT |
| Dependabot | Dependency and action updates | Weekly PR | Service |
| SOPS 3.13, age 1.3 | Secret encryption | Binary version pinned | MPL-2.0 / BSD-3-Clause |
| cosign, git-cliff | Image signature, release notes | Binary version pinned | Apache-2.0 / MIT |
| pre-commit | Pre-commit checks | `.pre-commit-config.yaml` | MIT |
| VS Code, Dev Containers, Docker Desktop | Shared local environment | Container definition in the repository | MIT / commercial terms |
| Bruno, DBeaver | API and database client | Local installation | MIT / Apache-2.0 |

The ty in Table 6 is Astral's new type checker. It is still in a 0.0.x beta version and promises no stable API. For this reason it runs for information only, and the gate is mypy. The MPL-2.0 licence of axe-core is copyleft at the file level. Because it is only a development dependency, it has no effect on the product code. Docker Desktop is used only in local development and under its own licence terms. Docker Engine runs on the server.

### 11.5 Quality gates

Table 7 gives the merge and release gates with their tool, threshold and the error each prevents. The thresholds are measurable and are checked automatically in CI. The only exception is human review. For example, the migration gate prevents a migration that lacks an `alembic downgrade` step from entering main. Such a migration would be noticed in production when a rollback was needed.

Table 7. Quality gates

| Gate | Tool | Threshold | What it prevents |
| --- | --- | --- | --- |
| Lint | ruff, mypy, eslint, tsc, import-linter | 0 errors | Type errors, layer violations |
| Unit | pytest, Hypothesis, Vitest | All tests pass. Line coverage in the domain package ≥ 90% | Regression in the interval, cent and trend rules |
| Contract | Spectral, oasdiff, Schemathesis | 0 errors, 0 breaking differences, 0 responses outside the schema | Deviation from the contract (SRV-01) |
| Migration | Alembic, `pg_dump` difference | Forward–back–forward succeeds, schema difference 0 | A migration that cannot be rolled back |
| End-to-end | Playwright, axe-core | Critical flows pass on Chromium and WebKit. 0 serious accessibility violations | Recording and playback regression (NFR-03) |
| Security | Trivy, pip-audit, pnpm audit | 0 high and critical vulnerabilities that have a fix | A dependency with a known vulnerability |
| Image | Docker Buildx | Build succeeds, non-root user | An image that does not run |
| Review | CODEOWNERS | Approval of the other member | An unreviewed change by one person |
| Staging | Playwright `@smoke` | Smoke test passes | Tagging a broken release |
| Production | `/healthz`, smoke test | Healthy for 5 minutes | A broken release staying in place |
| Processor version | `eval/` set-up | KAB-11–KAB-13 thresholds | Release of a method with low accuracy |

The last row of Table 7 is not a PR gate but a release gate. A PR that changes the worker's pitch method or model file cannot change the `processor_version` value in production without a closed-set report. The end-to-end tests run on the Chromium and WebKit engines. The Edge and real Safari profiles are additionally tested manually in KAB-22.

## 12. Test strategy

Figure 15 shows the tests as a pyramid with eight levels. At the base there are many fast unit tests, and at the top there are few slow and expensive human observations. To the right of each level are written the tools, and to the left the acceptance IDs tested at that level. The unit level does not close a KAB on its own. It feeds the rules on which the upper levels depend, such as the interval [startMs, endMs), the cent formula and the trend rule. For example, the result 1200 × log₂(392 / 392) = 0 cents is a Hypothesis property test. The same formula is tested once more in KAB-11 with the labelled set.

![Eight test levels from unit tests to human observation, and the acceptance IDs tested at each level](mimari/sekiller/A15.svg)

Figure 15. Test pyramid and acceptance mapping

Integration tests run with a real PostgreSQL 18, and no fake database is used. This is because the behaviour of the lease, `SKIP LOCKED` and lock order can be tested correctly only on a real database. For example, one test sets two workers on the same job and verifies that only one publishes. Another test deletes the attempt while a publication is in progress and verifies that the late result is discarded. In the integration tests, the external language model is replaced with a fake `ExplanationProvider`. This fake gives correct, wrong-valued and reversed-direction responses in turn (KAB-19). Table 8 gives the main test level and tool of each acceptance scenario.

Table 8. Acceptance scenarios, test levels and tools

| Acceptance | Test level | Tool and evidence |
| --- | --- | --- |
| KAB-01 | End-to-end | Playwright, fake microphone and permission denial |
| KAB-02 | Integration, end-to-end | Concurrent repeat with pytest, dropped response with Playwright |
| KAB-03 | Performance | Latency set-up, screen capture, ≥100 events per profile |
| KAB-04 | Worker component | Labelled WAV, MP3 and corrupt file |
| KAB-05 | Worker component | Key, octave and alignment examples |
| KAB-06 | End-to-end, performance | Two sources with Playwright, playback offset measurement |
| KAB-07 | Manual | Cross-reading of the explanation text and the clip |
| KAB-08 | End-to-end | A/B playback and mismatch screens |
| KAB-09 | Integration | Four-direction and insufficient-count examples |
| KAB-10 | End-to-end | Re-login and five states |
| KAB-11 | Worker component | `eval/`, mir_eval, closed set |
| KAB-12 | Worker component | `eval/`, pause matching code, syllable rate |
| KAB-13 | Worker component | `eval/`, negative groups |
| KAB-14 | Integration | Source chain and missing-link examples |
| KAB-15 | Integration | Re-analysis and idempotency key repeat |
| KAB-16 | Contract | Schemathesis, two-account request set |
| KAB-17 | Operations | Deletion, clean-up record and restore drill |
| KAB-18 | Integration | Lease takeover, upper time limit, state sequence |
| KAB-19 | Integration | Fake provider, masked network payload |
| KAB-20 | Integration | Outage simulation, local template |
| KAB-21 | End-to-end | axe-core and keyboard tasks, screen reader manual |
| KAB-22 | Manual | Five browser profiles, version record |
| KAB-23 | Human observation | 6 speech and 6 music participants |
| KAB-24 | Operations | Installed schema, table count, sample query |
| KAB-25 | Operations | Independent session on the domain name, smoke test |
| KAB-26 | Manual | Three submission records and the date of the first code commit |

The worker component rows in Table 8 depend on the rule that the closed set is not opened before acceptance ([Work Plan, labels and reproducibility](02-dogrulama-ve-is-plani.md)). During development only the development set is run. The closed set is run only at the moment a processor version becomes a release candidate, and only once. The result is stored under `eval/reports/`. Each piece of acceptance evidence is recorded with the KAB ID, the test source, the environment, the expected and observed result, and the state passed, failed or not run. At the start, all scenarios are in the “not run” state.

## 13. Traceability

Table 9 links each of the twenty-eight requirements to the decision of this report, the component that meets it, the tool or evidence used and the acceptance scenario. The table is read in two directions. For example, a reader starting from NFR-02 reaches MK-04 and the WavEncoder and ClipPlayer components, and from there KAB-06. In the reverse direction, someone who wants to change Garage finds the affected rows by searching for MK-10: FR-06, VER-03 and VER-04. The source needs and work items are in the matrix of the [Verification and Work Plan](02-dogrulama-ve-is-plani.md), and the design decisions and UML views are in the [System Design Report](03-sistem-tasarimi.md), with the same identifiers. The entity–relationship views of the physical schema in the design report are E03 and E03b.

Table 9. Requirement, decision, component, tool and acceptance trace

| Requirement | MK | Component | Tool or evidence | Acceptance |
| --- | --- | --- | --- | --- |
| FR-01 | MK-02, MK-03 | CaptureWorklet, recording screen | Playwright, fake microphone | KAB-01 |
| FR-02 | MK-04, MK-05, MK-07 | UploadQueue, AttemptService | `idempotency_records`, pytest | KAB-02 |
| FR-03 | MK-03 | PitchWorker, TraceRenderer | pitchy, uPlot, `performance.mark` | KAB-03 |
| FR-04 | MK-09 | ReferenceService, reference-preparation job | ffmpeg, RMVPE | KAB-04 |
| FR-05 | MK-09 | Worker alignment step | Two-anchor passage alignment, key shift | KAB-05 |
| FR-06 | MK-04, MK-10 | ClipService, ClipPlayer | Range read, Playwright | KAB-06 |
| FR-07 | MK-16 | ExplanationService | LocalTemplate, schema-bound output | KAB-07 |
| FR-08 | MK-05 | ComparisonService | `GET /comparisons` | KAB-08 |
| FR-09 | MK-01, MK-07 | SummaryService, domain package | `history_summaries`, Hypothesis | KAB-09 |
| FR-10 | MK-02, MK-15 | History page, session | TanStack Query, Playwright | KAB-10 |
| OLC-01 | MK-09 | Worker pitch step | pYIN, RMVPE, mir_eval | KAB-11 |
| OLC-02 | MK-09 | Worker speech step | Silero VAD, syllable kernel | KAB-12 |
| OLC-03 | MK-03, MK-09 | Worker, TraceRenderer | Gap reason, negative groups | KAB-13 |
| VER-01 | MK-07 | Evidence chain query | Composite foreign keys | KAB-14 |
| VER-02 | MK-08, MK-09 | AnalysisService, worker | `processor_version`, lease token | KAB-15 |
| VER-03 | MK-10, MK-12, MK-15 | Middleware, ClipService | Cookie, ownership check, Schemathesis | KAB-16 |
| VER-04 | MK-08, MK-10, MK-11 | DeletionService, backup job | Deletion ledger, pgBackRest, restic | KAB-17 |
| SRV-01 | MK-06, MK-08 | State endpoint, queue | oasdiff, Schemathesis | KAB-18 |
| SRV-02 | MK-16 | AnthropicAdapter | Allow-list, fake provider | KAB-19 |
| SRV-03 | MK-16, MK-17 | ExplanationProvider port | 4 s limit, `explanation_fallback_total` | KAB-20 |
| NFR-01 | MK-03 | Browser pipeline | Latency set-up | KAB-03 |
| NFR-02 | MK-04 | WavEncoder, ClipPlayer | Playback offset measurement | KAB-06 |
| NFR-03 | MK-02 | React Aria components | axe-core, screen reader | KAB-21 |
| NFR-04 | MK-02, MK-13 | Single-page application | Five profiles, Playwright | KAB-22 |
| NFR-05 | MK-02 | Review screen | Participant tasks | KAB-23 |
| KST-01 | MK-07 | PostgreSQL 18, 18 tables | Alembic, sample query | KAB-24 |
| KST-02 | MK-12, MK-13, MK-14 | Caddy, VPS, domain name | Uptime Kuma, smoke test | KAB-25 |
| KST-03 | MK-18 | Repository and submission record | This report, submission receipts | KAB-26 |

In Table 9, every requirement has at least one decision and one acceptance. Some decisions appear in many rows. MK-09 appears in six rows and MK-16 in three rows. When these two decisions change, all the affected acceptances are run again. If the acceptance of a requirement fails, the component and tool columns in Table 9 are examined first and, if necessary, the decision record is updated with a new identifier.

## 14. Risks, cost and schedule

### 14.1 Risks

Table 10 gives the risks arising from the architecture and tool choices with their early symptom, countermeasure and owner. The owners are the roles in the work plan. The risks are reviewed every week in the risk view on the GitHub Projects board. For example, Hetzner prices rose twice in 2026. For this reason the hosting risk is monitored by checking the cost item every month.

Table 10. Risks

| Risk | Symptom | Countermeasure | Owner |
| --- | --- | --- | --- |
| pgBackRest depending on a single maintainer | Releases or security fixes stop | WAL-G 3 fallback plan, monthly restore drill | Data developer |
| pitchy being unmaintained | Error on a browser update | The code is taken into the repository and kept behind its own interface | Application developer |
| Demucs weight licence | There is a wish to take separation onto the default path | Evaluation candidate only, RMVPE default | Audio measurement lead |
| No versioning or object lock in Garage | A need for immutable backups arises | restic backup, Hetzner Object Storage if needed | Data developer |
| The VPS is a single point of failure | The external monitor reports an outage | 4-hour recovery goal, a new machine with compose | Release lead |
| Hetzner price rise or stock problem | The monthly bill rises | Portable compose, monthly budget check | Release lead |
| A breaking change in a FastAPI minor version | The contract test breaks in the upgrade PR | Minor version pinned, separate PR, Schemathesis | Application developer |
| Supply chain attack | An unexpected action or image change | SHA pinning, cosign, Trivy, Dependabot | Release lead |
| Slowdown on shared vCPUs | The age of the oldest waiting job rises | Move to CCX23, concurrent job limit | Release lead |
| The pitch method cannot pass the threshold | The instrumental rate on the closed set is below 80% | torchcrepe candidate, uncertainty display | Audio measurement lead |
| Data transfer abroad | Real user acceptance approaches | Privacy notice, legal basis clarified with an adviser | Report lead |
| No disk encryption | Disk access on the provider side | Backups encrypted, LUKS as a later improvement | Data developer |

### 14.2 Monthly cost

Table 11 gives the monthly cost of the single machine on which production and staging run together. Prices exclude VAT and were taken from the provider pages dated 28 November 2026. The external explanation item is an estimate. The example calculation is as follows: 1000 explanations a month, with about 400 input and 120 output tokens per explanation. The price of Opus 5.5 is 4 US dollars per million input tokens and 20 US dollars per million output tokens. The input costs 1000 × 400 = 400,000 tokens × $4 / 1,000,000 = $1.60. The output costs 1000 × 120 = 120,000 tokens × $20 / 1,000,000 = $2.40. The total is about $4. At low effort too, the model's thinking tokens are billed as output. The real output amount is measured in the pilot from the `usage` field of the response, and the table is updated. Because the external explanation is off by default, this item is zero until it is turned on.

Table 11. Monthly cost estimate

| Item | Service | Amount |
| --- | --- | --- |
| Server | Hetzner Cloud CPX42, Finland | €59.49 |
| Remote backup | Hetzner Storage Box BX11, 1 TB | €3.20 |
| Domain name | `.app`, about $15 a year | ≈ $1.25 |
| External explanation | Anthropic API, `claude-opus-5-5`, 1000 explanations | ≈ $4 |
| Code, CI and images | GitHub, free tier of Actions and GHCR | $0 (quota not verified) |
| External monitor | Uptime Kuma or a hosted free monitor | €0 |
| Total | Excluding VAT, prices of 28 November 2026 | ≈ €62.69 + $5.25 |

The server item in Table 11 may not include the separate charge for the primary IPv4 address. This charge could not be verified from the provider page and will be added at the time of purchase. If a move to the dedicated CCX23 becomes necessary, the server item becomes €73.49. With the CPX42 the monthly total is under 70 euros; if the move to CCX23 is made, it is about 77 euros plus usage.

### 14.3 Schedule

Figure 16 shows the implementation schedule from U0 to U30 as a Gantt chart. The top row is the IS-00 submission record, which is the precondition for coding. Then comes the walking skeleton running on the domain name at U0. IS-01 proceeds on days U1–U4, IS-02 on U5–U9, IS-03 on U10–U14 and IS-04 on U15–U19, in order. IS-06 on U20–U23 and IS-05 on U20–U24 are parallel, because both depend on the shared measurement chain of IS-04. IS-07 is on U25–U29 and IS-08 on U30. The arrows show the dependencies in the work plan, and the bar colours show the roles. The marker at U24 is the restore drill. The note in the figure recalls that the backup clean-up record of KAB-17 will be created about 28 days after the deletion and that the acceptance stays open until that day.

![Order of the work items IS-01–IS-08 from the U0 walking skeleton to the U30 live release, IS-05 and IS-06 running in parallel, and the U24 restore drill](mimari/sekiller/A16.svg)

Figure 16. Implementation schedule: U0–U30

The work is tracked in GitHub Projects. Each IS item is a main work record and is divided into sub-records. The records have the fields IS ID, KAB ID, target U day and owner. The board consists of four columns: To do, In progress, In review, Done. A PR carries the record's identifier in the branch name (`feat/IS-02-live-trace`) and in its description, and when it is merged the record closes on its own. A KAB scenario moves to the “Done” column only when its evidence is recorded in the form given in the work plan. For example, the card of IS-02 does not close without the KAB-03 p95 table and the KAB-12 and KAB-13 reports being attached.

## 15. Gate for starting to code

The course guidelines require the three reports to be submitted before coding (KST-03). For this reason the first implementation code commit is made after the official submission record of the System Requirements Report, the System Design Report and this report. KAB-26 verifies this order by comparing the dates of the submission receipts with the date of the first implementation code commit. Until this report, only documents, contracts and document production tools have entered the repository.

The first task after submission is the walking skeleton at U0. U0 is the skeleton day before U1 in the 02 plan. The skeleton is the thinnest flow that passes through all the layers, and it is published from the very first day on the live domain name, with the full CI/CD pipeline. The flow is as follows. The user logs in, takes a 2-second recording and saves it. They see the recording in the history list and play its clip. This flow tests the browser audio pipeline, the idempotency key, the API, PostgreSQL, Garage, Caddy and the staging and production deployment all at the same time. The live trace, the analysis and the external explanation are not in the skeleton. Once the skeleton works, every later piece of work is added on top of a pipeline that already runs. This way, the live delivery risk of KST-02 is not left to U30.

The checklist for the first week is as follows.

1. Record the submission receipts of the three reports under `docs/` and start the KAB-26 evidence.
2. Buy the domain name and write the A, AAAA and CAA records.
3. Set up the CPX42 machine. Configure the SSH key, UFW, fail2ban, unattended-upgrades and the Hetzner firewall.
4. In the repository, create the folders in Figure 12, `uv.lock`, `pnpm-lock.yaml` and the `.devcontainer/` definition. Move the contracts under `contracts/`.
5. Generate the Alembic base migration from the `veri-modeli.sql` file and define the three database roles.
6. Set up the seven PR checks, the staging deployment and the approved production environment in GitHub Actions. Pin all actions by SHA.
7. Generate the SOPS and age keys and record them in the two team members' password managers.
8. Set up pgBackRest, restic and the deletion ledger job, take the first backup and make the first restore attempt.
9. Implement the walking skeleton, try it from the domain name in an independent browser session and record the first evidence of KAB-25.
10. Open the IS-01–IS-08 records on the GitHub Projects board.

The open decisions and the paths to close them are below. When each one is closed, a new paragraph is added to the decision record.

- **Finalising the pitch method.** pYIN for the person's own voice and RMVPE for the reference are the defaults. If the first pilot is not close to the thresholds on the development set, torchcrepe is tried. The decision is recorded at the end of IS-02 and IS-03, before the closed set is opened.
- **Source separation.** htdemucs is tried only in the evaluation. It does not enter the production path until the weight licence is clarified and it shows benefit on the KAB-13 negative groups.
- **Domain name.** `vocalscope.app` is an example name. Availability and price are recorded at the time of purchase.
- **Server type.** The start is with the CPX42. The queue-age measurements of the first two weeks determine the need for CCX23.
- **External explanation.** In production, the flag starts as `local`. The move to the `anthropic` value is made only after KAB-19 and KAB-20 have passed in staging and the privacy notice has been updated.
- **Legal basis for transfer abroad.** Clarified with an adviser before real users are accepted. Until this date only the team and permitted test participants are used.
- **Disk encryption.** LUKS is outside the first version. It will be reconsidered in a release after the course.
- **Recording duration limit.** The 10-minute limit is reviewed after the first user sessions.

When this report is accepted, all the choices that TK-10 postponed are decided. The next pieces of evidence are measured results: latency, accuracy, restore and the live domain name. These are entered against the relevant KAB IDs during implementation.
