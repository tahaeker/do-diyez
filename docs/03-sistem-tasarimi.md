# VocalScope · System Design Report

**Phase 3 · Version 1.1 · 30 November 2026**  
Sude Yıldırım (230201075) and Yasin Taha Eker (230201042)

## 1. What can the user see and hear?

A singer recording a chorus notices on the graph that they were late on the second note. They finish the recording, select the area around the transition, and listen first to their own delivery and then to the matching part of the song. An actor, by contrast, listens to two readings of a line back to back without setting a target. In both cases the user has the last word on the interpretation. The basic unit of the design is an **audio interval** whose source is known and which can be replayed.

This report turns version 1.0 of the [Product Definition](01-urun-tanimi.md), the [System Requirements Report](02-sistem-gereksinimleri.md) and the [Verification and Work Plan](02-dogrulama-ve-is-plani.md) into a design. Decision KDG-01 provides a live visual trace during recording and a factual explanation after recording. In the “watch, then listen” flow, the goal line is visible during recording. The playback controls for the attempt and reference sounds open when recording ends. This way the reference does not re-enter the microphone from the speaker.

The concrete attachments of the design are the [offline visual workspace](calisma-alani/tasarim.html), the [service contract](tasarim/sozlesmeler/openapi.yaml), the [relational schema](tasarim/sozlesmeler/veri-modeli.sql) and the [data dictionary](tasarim/sozlesmeler/veri-sozlugu.md). This document is the second of the three course reports before coding. The formal submission, human review and the acceptance results of the running product require separate evidence. [Course guidelines](taslak/project-proposal-guidelines%20%281%29.pdf)

## 2. Device, user and system boundary

**TK-01 · Keep the recording and the live trace in the browser.** On the desktop, the user chooses a working mode, optionally adds a target and a reference, and then asks for microphone permission with “Start recording”. The browser reports the permission, the device and the current recording state in text. The first sample of the sound is the zero point of the attempt. On screen, the user's own voice is drawn as a solid line and the target as a dashed line. An unmeasurable area carries a hatch pattern and a reason label. While the reference is being prepared, the user's own trace keeps running. If the microphone is closed, recording stops and the duration of the captured part is shown. The user can explicitly save the existing part, discard it or return to their history.

**TK-02 · Make the saving decision visible.** “Finish and save” closes the capture. Until the sound is accepted as permanent, the screen shows “Sending” or “Retry to save”. The temporary sound and the idempotency key are kept in that tab throughout the retries. Because closing the tab can lose an unsent sound, the user is warned before leaving in this case. When the connection is lost, the capture and the local trace in the open session continue. Opening the protected history and saving permanently require access to the server.

In Table 1, each row shows which component owns which decision as a sound travels from the microphone to the history, and what the user sees when something fails.

Table 1. Responsibilities at the system boundary

| Component | Responsibility | What the user sees on failure |
| --- | --- | --- |
| Desktop browser | Permission, sampling, temporary sound, live measurement, drawing and keyboard selection | A microphone or permission error is written out. Earlier recordings can be opened. |
| Web service | Session, ownership, request repetition, history, playback and deletion | If the submission response is lost, the same operation is repeated. |
| Analysis worker | Reference melody preparation, versioned attempt measurements and source mapping | The real state of the job is visible. The stored sound can still be listened to separately. |
| Relational database and private audio store | Owner, version and evidence links, and permanent storage of the sound | A missing sound is not reported as success. Access to a deleted sound is closed. |
| Optional external explanation service | Limited language output based on selected numeric measurements | The local explanation takes over. The stored recording and graph open. |

The main entry point on the phone is the history list. Selecting a recording from the list opens the recording's job state, its list of measurements and its sound. Recording, live trace and review are tested together on Windows Chrome, Windows Edge and macOS Safari. History, results and playback are tested on Android Chrome and iOS Safari. Accounts cannot reach each other's private sounds or the references they prepared from files. The ready catalogue example is the shared reference of the application.

## 3. Sound, time and comparison

**TK-03 · Keep every sound on its own clock.** The browser keeps the sample count and the real sampling rate together. The time within a recording is found by dividing the number of samples since the first sample by the number of samples per second. The drawing clock and the moment a network request finishes do not determine the start of the recording. If a decoding or resampling delay is carried into the timeline, the start offset is found by calibration. The time information is tied to the stored or decoded version of the private sound. The same passage must open at the same media time at a different sampling rate. [W3C Web Audio API](https://www.w3.org/TR/webaudio-1.0/)

At the service boundary, all intervals are integer milliseconds in the form **[start, end)**. The start is included and the end is excluded. The validity condition is zero ≤ start < end ≤ the duration of the relevant source. Consecutive clips do not play the sample at the shared boundary twice. The player converts milliseconds into the decoded sample sequence of the relevant sound. After an approximate jump to an MP3 packet, decoding up to the first requested sample and trimming prevents time drift.

**TK-04 · Compare pitch and time independently.** When a reference is prepared, the source type, version, valid vocal regions, source times and frequencies are stored. For a file, the WAV/MP3 container and decodable audio are verified. For an upload with instruments, the dominant vocal candidates are evaluated for continuity and uncertainty. The confidence threshold to be tested on the acceptance set is tied to the processor version. Silence, instrument-only parts and indistinguishable vocals are marked separately. The user can listen to their own sound even in a part where no mapping can be established.

The passage mapping links the selected start of the reference and the entry of the attempt through a shared marker or the reliable notes around it. The first version compares a short passage between two reliable markers at the same local speed. If the tempo drifts, a new passage is mapped with a new independent marker, or the relevant part is shown as insufficient. The transition under examination is kept out of the independent markers that verify this mapping. Aligning the transition perfectly with itself erases the very delay that is meant to be measured. If there is no reliable independent marker, the mapping is shown as insufficient. Before recording starts, the user selects the passage entry in the reference. During recording, on the desktop, the user can leave an entry marker when they reach that passage. These two markers give the first mapping for the live target. If the user does not leave an entry marker, the live screen follows their own trace. After recording, the worker checks the independent note or pause pattern around the passage. If no consistent second marker is found, it does not publish an exact transition difference. The source and version of the verified mapping at the end of the recording are stored with the result.

**Music example.** In attempt D1, [24000, 24800) ms and in reference R1, [40000, 40800) ms are the same passage. The passage start was previously determined as 23900 ms in D1 and 39900 ms in R1. In this example the two axes run at the same speed. The second note of the reference starts at 40000 ms. The transition at 24220 ms in the attempt is **220 ms late** relative to the expected entry of 24000 ms on its own axis. The two selected clips are opened with separate buttons. This selection plays the start of the second note in the reference. A user who also wants to hear the transition from the previous note moves the start back by 100 ms. D1 becomes [23900, 24800) and R1 becomes [39900, 40800) ms. This way the end of the previous note is audible in both recordings.

The key selection is an integer semitone offset, and its default is zero. The transposed target is found with the original Hz × 2^(semitones / 12). If the target is 440 Hz and the selection is −2, the new target is about 392 Hz. A person singing 392 Hz is about 200 cents below the original target and about 0 cents from the selected target. The signed pitch difference is the value 1200 × log₂(measured Hz / transposed target Hz). A positive value means higher and a negative value means lower. The local +220 ms transition difference is preserved in both keys. The reference button plays the stored original clip and labels it as such. The key selection changes the comparison target.

**Speech example.** In the first reading of the line “We will do this today”, there may be a 280 ms pause between 18420 and 18700 ms. In labelled voiced parts, pitch is shown in Hz. The direction between two voiced parts describes the change within the same person's recording. The syllable rate is the number of audible syllables in the selected window divided by the window's duration in seconds, pauses included. For example, 15 syllables in six seconds is 2.5 syllables/s. The evidence may show that a pause was made before a word. Whether the emphasis carries the emotion the actor wants is for the actor to decide by listening to the two recordings.

## 4. Audio recording, analysis version and evidence

**TK-05 · Make every finding versioned and listenable.** An attempt is the performance the user sang or spoke once. Two analysis versions can exist for the same sound. Each analysis carries its own processor version, working context, measurements and, where used, the reference version. While a new version is being completed, the previous ready version can be opened. When a version is selected, the source of the finding in the history is preserved. A measurement carries a specific interval, a type, a numeric value and a fixed unit. An insufficient region carries a reason code. Silence encoded as zero Hz is not counted as a valid pitch.

The physical schema has 18 relational tables. The account is bound to sessions through a normalized e-mail and an Argon2id password digest, and it determines access. The target and the attempt are separate entities. The attempt and the record of its private sound are stored separately from the reference's source, versions and melody segments. The time-series segments of a version carry the measurable sound and the gaps. The foreign keys between analysis, the reference used, evidence window, measurement and finding prevent mixing between sources. The summary and its supports make the trend traceable. The idempotency key and deletion records manage concurrency and restoration. The keys, cardinalities, index rationales and a sample query are in the [data dictionary](tasarim/sozlesmeler/veri-sozlugu.md), and the enforceable constraints are in the [PostgreSQL schema](tasarim/sozlesmeler/veri-modeli.sql).

**Tracing a finding.** The server resolves the owner from the session. It goes from the finding to its measurement, then to that measurement's evidence window, the analysis and the attempt D1. It verifies that the user is the owner of D1 and checks the deletion state. It decodes the interval at D1's sample time from the private sound. When the matching reference is requested, the R1 version used by the analysis input and R1's own interval are additionally verified. This order prevents opening the sound of another recording in the same second or of a new analysis version.

**TK-06 · Require different evidence for listening and for progress.** Opening a valid interval does not require a finding, a target or a measurement. Intervals selected in two separate attempts are enough for qualitative A/B listening. The order, interval and, where present, the target, passage and key differences of A and B are labelled separately. A numeric comparison requires a shared target, the same passage, a compatible key basis, scale, valid measurements and a comparable analysis definition. Older versions count as equivalent only if they were computed under the same definition. Two analyses of one attempt do not increase the evidence count.

A trend rests on at least three separate attempts, each with an openable clip. The absolute distance of the same measure from the target is compared in time order. The uncertainty bound depends on the measurement version and the labelled calibration. For the difference between two neighbouring attempts, the 95th-percentile uncertainty margins of the two measures are added together. If one of these margins is unknown, no numeric direction is published. If successive distance differences stay within this bound, the result is written as stable. If all meaningful differences point the same way, it is written as approaching or moving away, and if they point both ways, as mixed. For example, transition differences of +600, +350 and +100 ms support approaching the target if each of the two decreases exceeds the uncertainty. If a clip is deleted and at least three comparable attempts remain, the summary is recomputed from the remaining evidence. If two attempts remain, the trend is withdrawn. The two attempts can still be listened to.

## 5. Service, continuity and privacy

**TK-07 · Make durable operations resilient to repetition and deletion.** The browser keeps the idempotency key of the same submission. The server binds the owner, the operation, the key and the content digest of the request. The same key and the same content return the same resource. The same key with different content returns a conflict. Multiple concurrent submissions are ordered by a uniqueness constraint. The sound is first written to a private temporary object with its integrity verified. The attempt, the sound link and the request result are made visible in a single database transaction. If an error occurs before persistence, the incomplete record does not appear in the history. Orphaned temporary objects are removed by timed cleanup.

A stored attempt can be opened on its own. Explicitly requesting the first or a later analysis opens a version on the existing attempt. Reading the state does not restart the job. The worker claims a pending version with `FOR UPDATE SKIP LOCKED` under a 60-second lease and renews the lease every 20 seconds. The lease token prevents the same job from being published twice. If the analysis has a reference branch, it is claimed in the same transaction with the same token. Another worker can directly take a `processing` row whose lease has expired, using a new token. The sweeper in the worker's hourly maintenance loop marks pending or processing versions that exceed the `ANALYSIS_MAX_AGE` limit (default 30 min), measured from `queued_at`, as failed with the code `processing_timed_out`. A worker that takes over a timed claim re-verifies the current claim, the attempt and, if present, the reference before publishing a result. The check and the publication are inside the same database transaction. In a race with deletion, the lock order is fixed. If the deletion completes first, the late result is discarded. If the result completes first, the deletion removes this result from access as well. The state of the user's own sound and the state of the reference comparison are read separately. The result query of a ready version can be narrowed by start and end. For a trace, time and Hz or the gap reason are returned, and for a finding, the measure's value and unit. For long traces, the next result page is read while staying on the same version.

In Table 2, each row shows which user operation ends in which resource. The full path parameters, return schemas, status codes, authorization and retry rules are in the [OpenAPI contract](tasarim/sozlesmeler/openapi.yaml). The contract format follows the [OpenAPI 3.1.1](https://spec.openapis.org/oas/v3.1.1.html) definition.

Table 2. Durable effect of operations and the way back

| User operation | Service response | Repetition or exception |
| --- | --- | --- |
| Save, open history | An attempt identifier and the current state of that attempt | A lost response is retrieved with the same key. A new performance uses a new key. |
| Select or upload a reference | Catalogue or private source, a specific version, preparation state and melody trace | While preparation continues, the user's own sound trace and recording can be used. |
| Re-analyse, read state | A new version and its state: pending, processing, ready, insufficient or failed | Polling is read-only. The original sound can be opened from a failed version. |
| Examine and listen to a clip | The attempt interval and, if present, the mapping in the authorized reference version | An interval without measurements opens. An invalid bound is rejected. Each sound is requested separately. |
| Listen to A/B or open the summary | Two labelled clips, or separate source clips for each claim | A non-comparable context is stated. If evidence is insufficient, no trend is shown. |
| Confirm deletion | Closing of access and withdrawal of the affected evidence | A repeated deletion produces no additional result. A late publication cannot bring the record back. |

The account is managed with `POST /accounts`, sign-in with `POST /session` and sign-out with `DELETE /session`. The account-creation request always gives the same 202 response, so it cannot be discovered whether an e-mail is registered. The password is hashed with Argon2id. On sign-in, a new `__Host-vocalscope_session` cookie is issued and the server stores only the SHA-256 digest of the cookie. The session ends after 7 days of inactivity or 30 days after sign-in, and when the password changes, all sessions of the account are revoked. Ownership is checked separately when the list, the analysis, the clip definition and the sound bytes are requested. A user identifier coming from the client does not count as proof of authority. The session cookie is protected. On state-changing requests, the browser origin and the session are verified. A private object key is never turned into a public URL. The client is not given a permanent playback link for a private sound that bypasses authorization. Ownership is re-checked on later playback and partial-content requests. No shared cache is applied to private responses. When the session ends, the player stops and temporary resources are released.

On confirmation of deletion, the server cuts access, invalidates the affected summaries and records the deletion trace. The next summary query is recomputed from the remaining sources, or the direction is withdrawn if there is not enough evidence. Active copies are planned for deletion within 24 hours at most, and backup copies within 30 days at most. The deletion ledger is kept outside the restored backup. The backup is loaded into an isolated area, the ledger is reapplied, old jobs and objects are cleaned, and only then is access opened. If a private reference is deleted, that source's sound, melody versions, and the comparison and trend supports tied to it are withdrawn. The user's own recording, their own sound measurements and the intervals independent of the reference continue to open.

**TK-08 · Enforce the limit of the external explanation on the server.** If a compatible measurement exists, the server can produce the local sentence first. When the external service is used, the allow-list builds a new message. For a note transition, for example, only the goal code, the signed delay value and the fixed ms unit are sufficient. Sound, files, identity, timestamps, the audio-interval link, free-text goal text and song lyrics do not enter the external request. The measure type, sign, unit, direction and numeric value of the reply are verified against the local record. An unexplained reason, a work instruction, a wrong sign or a late reply is discarded. The text of the selected interval is added on the server. On timeout or interruption, the local explanation opens. An insufficient measurement produces only a reason label.

## 6. User interface and deployment

**TK-09 · Offer every selection on the graph in text as well.** On the working screen, the order is target and reference, microphone, live state and finish. In the result, the recording name and version are followed by the start/end inputs, the findings and separate playback buttons. Selecting a finding with the keyboard fills in the time fields. The user can open a free interval by entering milliseconds by hand in these fields. Which bound the error is on can be read in the same field. The accessible name of a button includes the source and the interval. The target is shown as a dashed line, the personal trace as a solid line, and a gap with a pattern and text. A screen reader announces the recording state and the completed selection. Because voicing every continuously changing sample would disrupt focus, the live data also has a separate text summary. [WCAG 2.2](https://www.w3.org/TR/WCAG22/)

**TK-10 · Use a deployment that a two-person team can operate.** The browser application is reached over HTTPS from a live domain name. The same-origin web service manages the session, ownership and sound access. A continuously running analysis worker separates long computations from request time. PostgreSQL holds the order of operations and the relations, and the private object store holds the sounds. The backup and the deletion ledger are in a restricted area. The external explanation is called only from the server. Raw sound does not cross this boundary. The first design is a modular server and a separate worker process. The domain name, hosting provider, runtime, analysis library and deployment tools are decided, with rationale and cost, in the [Software Architecture and Development Tools Report](04-yazilim-mimarisi-ve-araclar.md). The technology names seen in this report's figures rest on those decisions. For example, Caddy, FastAPI, the analysis worker, PostgreSQL 18 and the Garage object store run with Docker Compose on a single VPS.

For release acceptance, the team will open the domain in an independent browser session, complete the record–review path with an authorized user and record the environment. In the trial of a controlled service interruption, a late job and a return from an isolated backup, the date, version and anonymous event counts are kept. No sound or personal text is added to the log evidence. These are product checks to be run.

## 7. Which uncertainty is closed by which evidence?

In Table 3, you will find the conditions under which the numeric targets will be tested and the role that will read the result. For measurement approval, the versioned sample set, the labelling method, the sample count and the failed events are reported. The D1 and R1 values in this text are sample data. [Phase 2 acceptance protocols](02-dogrulama-ve-is-plani.md)

Table 3. Evidence to test the design decisions

| Priority and topic | Decision method and acceptance target | Evidence owner |
| --- | --- | --- |
| 1 · Live latency | Time from audio intake to the first truly visible frame. At least 100 marked events in each desktop profile and working mode. An eligible event that is never visible counts as +∞. In the sorted series, the value at ceil(0.95 × N) is ≤300 ms. | Interface and audio roles · KAB-03 |
| 1 · Opening the right sound | Measure the real sound opened on two known axes. ≥95% of events within ±150 ms. A wrong source, attempt or a missing event is a failure. Link audio and screen events with a shared clock or a calibrated external recording. | Independent verifier · KAB-06 |
| 1 · Reference with instruments | Divide the frames with an absolute error ≤50 cents on a 10 ms grid by all labelled vocal frames. Clean vocal ≥90%, selectable mix ≥80%. Display rate on the same denominator ≥95% and ≥85%. Wrong pitch ≤5% in each negative group. | Audio role · KAB-11, KAB-13 |
| 2 · Speech | In pauses labelled ≥200 ms, match both bounds one to one within ±150 ms. Precision and recall each ≥90%. In windows ≥5 s including pauses, mean absolute rate error ≤0.5 syllables/s. | Audio role · KAB-12 |
| 1 · Authorization and persistence | Two accounts, a lost save response, a concurrent request, end of session, a result during deletion and a return from backup. Check the real state of the clip, the source and the summary separately. | Data and verification roles · KAB-02, KAB-15, KAB-16, KAB-17 |
| 2 · Comprehensibility and device | 6 participants in speech and 6 in music. In each group, ≥5 people find the moment unaided, listen to it and explain the difference between the two attempts. Keyboard, screen reader and five device/browser profiles are tested separately. | Human observer · KAB-21, KAB-22, KAB-23 |

For the reference with instruments, in the first technical experiment, intelligible vocals, dominant instruments and overlapping sounds are labelled separately. If the error is computed only on frames where sound is present, hard examples can be hidden. For this reason, accuracy, display rate and false positives in the negative groups are stored together. The choice of method and threshold for the worker depends on the result of this experiment. [Melody evaluation measures](https://mir-eval.readthedocs.io/stable/api/melody.html)

## 8. From requirement to design, from design to acceptance

In Table 4, every mandatory requirement is a row. For example, the path IHT-04 → FR-06 → TK-03 and U12 → KAB-06 → IS-04 follows opening an interval without a finding from the correct source. In the reverse direction, searching for U12 brings up all the rows that the same figure supports. The plates added in Version 1.1 are in the same column. For example, the VER-04 row goes to U03d, which shows the deletion life cycle, and to U11c, which shows the race between deletion and a late result. In the workspace, next to each plate, acceptance and work links generated from the same rows are available. The test input, acceptance steps, evidence and work owner are found under the same identifiers in the [Verification and Work Plan](02-dogrulama-ve-is-plani.md).

Table 4. Source need, requirement, design, acceptance and work links

| Source need | Requirement | Decision and visual | Acceptance | Work item |
| --- | --- | --- | --- | --- |
| IHT-01 | FR-01 | TK-01 · U01, U02, U03c | KAB-01 | IS-01 |
| IHT-01, IHT-06 | FR-02 | TK-02, TK-07 · U02, U03c, U04c, U11, E03b | KAB-02 | IS-01 |
| IHT-02 | FR-03 | TK-01, TK-03 · U02, U15 | KAB-03 | IS-02 |
| IHT-03 | FR-04 | TK-04 · U01, U03b, U04b, U07, U08, U14 | KAB-04 | IS-03 |
| IHT-03 | FR-05 | TK-03, TK-04 · U02b, U04, U04b, U12 | KAB-05 | IS-03 |
| IHT-04 | FR-06 | TK-03, TK-05 · U08, U12, U13 | KAB-06 | IS-04 |
| IHT-04 | FR-07 | TK-05, TK-08 · U07, U10, U12, U12b | KAB-07 | IS-04 |
| IHT-05 | FR-08 | TK-06 · U05, U14 | KAB-08 | IS-05 |
| IHT-05 | FR-09 | TK-05, TK-06 · U04, U04c, U05, U14, E01, E03b | KAB-09 | IS-05 |
| IHT-05 | FR-10 | TK-02, TK-09 · U01, U03 | KAB-10 | IS-05 |
| IHT-03 | OLC-01 | TK-04 · U02b, U03b, U04, U04b, U12 | KAB-11 | IS-03 |
| IHT-02, IHT-04 | OLC-02 | TK-03, TK-05 · U02, U02b, U08 | KAB-12 | IS-02 |
| IHT-02, IHT-04 | OLC-03 | TK-01, TK-04 · U02b, U03, U08, U15 | KAB-13 | IS-02 |
| IHT-04, IHT-06 | VER-01 | TK-05 · U04, U05, U10, U13, E01, E03b | KAB-14 | IS-04 |
| IHT-05, IHT-06 | VER-02 | TK-05, TK-07 · U03, U04c, U05, U11, U11b, E03 | KAB-15 | IS-04 |
| IHT-06 | VER-03 | TK-07 · U01, U04b, U09, U10, U11c, U13, E02, E03 | KAB-16 | IS-01 |
| IHT-06 | VER-04 | TK-06, TK-07 · U03, U03d, U04c, U09, U11c, E01, E03b | KAB-17 | IS-05 |
| IHT-01, IHT-06 | SRV-01 | TK-07 · U02b, U03, U07, U11b, U14, E03 | KAB-18 | IS-04 |
| IHT-06 | SRV-02 | TK-08 · U06, U07, U09, U10, U12b, E02 | KAB-19 | IS-06 |
| IHT-06 | SRV-03 | TK-08 · U06, U07, U12b, U14, E02 | KAB-20 | IS-06 |
| IHT-02 | NFR-01 | TK-01, TK-03 · U15 | KAB-03 | IS-02 |
| IHT-04 | NFR-02 | TK-03 · U12, U15 | KAB-06 | IS-04 |
| IHT-07 | NFR-03 | TK-09 · U02, U12 | KAB-21 | IS-07 |
| IHT-07 | NFR-04 | TK-09, TK-10 · U01, U09 | KAB-22 | IS-07 |
| IHT-04, IHT-07 | NFR-05 | TK-06, TK-09 · U12, U14 | KAB-23 | IS-07 |
| IHT-08 | KST-01 | TK-05, TK-07 · U04, U04b, U04c, U05, E01, E03, E03b | KAB-24 | IS-08 |
| IHT-08 | KST-02 | TK-10 · U07, U09 | KAB-25 | IS-08 |
| IHT-08 | KST-03 | TK-10 · U06, U09 | KAB-26 | IS-00 |

## 9. Review and next delivery

In the independent document review of version 1.0, 28 trace rows were compared with the source matrix. The 280 and 320 ms pauses of two separate readings were labelled. The examples were corrected so that the +220 ms finding belongs to D1's analysis A2, so that adding a 100 ms lead-in to the clip makes the previous note audible too, and so that an old but valid analysis version stays accessible. The physical schema created 18 tables in a temporary PostgreSQL environment. With two synthetic accounts, the ownership and version relations, the interval bounds and the preservation of the independent sound measurement when a reference is deleted were tested.

Version 1.1 brings three changes. First, the technical drawings were deepened. Classes carry typed attributes, operations, enumerations and constraints. The sequence diagrams show the real paths from the contract, the response codes and the alt, opt and par fragments. The deployment drawing names the selected technologies, ports and networks. Second, 11 additional plates were added: the worker pipeline, three state machines, two class views, three sequence diagrams and two physical-schema plates showing all 18 tables. The report therefore contains 28 plates and 45 figures. Third, authentication was added to the contracts. The OpenAPI contract now contains 14 paths and 20 operations, the `accounts` table carries an e-mail and a password digest, and the table count stays at 18. The contract was parsed as YAML, all `$ref` links were resolved and the examples were checked against the schemas. As each technical drawing is generated, text overlap, canvas overflow and text smaller than 14 pixels are checked. The smallest printed text does not fall below 7.5 pt. These results are the review record of the design attachments.

In the two-person team, the audio and data owner reviews the measurement, mapping and schema decisions. The interface and release owner reviews the recording, accessible selection, clip playback and deployment decisions. In the cross-review, each member runs the other's scenarios. Three examples that the product owner can listen to in particular are the interval without a finding, a single performance that was re-analysed, and the trend withdrawn with fewer than three pieces of evidence. Real user observations and product measurements will be entered against the Phase 2 acceptance identifiers during implementation.

In the eight-relative-working-day plan, on the first day the boundary and sample data are prepared, and on the second and third days the data/service and audio/time designs proceed in parallel. On the fourth and fifth days, the UML and reader visuals are produced from the same scenarios. On the sixth day, the contracts and traces are merged. Independent reading and correction are planned for the seventh day, and typesetting and human review for the eighth. The days express the work order for the team. The third course document, the [Software Architecture and Development Tools Report](04-yazilim-mimarisi-ve-araclar.md), gives this design's technology, deployment and development-process decisions. Moving on to coding requires the formal submission record of the three reports.

## 10. Reading the diagrams together

Each question is answered in one plate. The base plates have two visuals. In the first, the developer checks the relation, state or message order. In the second, the same event is told through what the user hears or sees on screen. The additional plates added in Version 1.1 are technical drawings only and elaborate a base plate. For example, U03c shows the recording and saving states in the browser, and U11c shows the race between deletion and a late result. U01–U15 and their additions cover all 14 UML diagram types. The activity, state machine, class and sequence types are told through several plates. E01, E03 and E03b elaborate the physical data, and E02 the information crossing to the external service. The technical drawings are produced as SVG by the Python generator in the [`tools/uml`](../tools/uml) package. The physical-schema drawings read the columns directly from the [PostgreSQL schema](tasarim/sozlesmeler/veri-modeli.sql). Figure numbers run consecutively in plate order. [OMG UML 2.5.1](https://www.omg.org/spec/UML/2.5.1/)

In Table 5, you will find the figure numbers of each view. In a base plate, the technical drawing comes first, followed by the reader visual. For example, U12 shows with Figure 31 and Figure 32 that the attempt and the song are heard from different seconds. How the external explanation is built when listening from these two sources is elaborated by the additional plate U12b, Figure 33.

Table 5. Index of the diagram plates

| View | Figures | View | Figures |
| --- | --- | --- | --- |
| U01 · Use case | 1 and 2 | U09 · Deployment | 23 and 24 |
| U02 · Activity | 3 and 4 | U10 · Profile | 25 and 26 |
| U02b · Activity, worker pipeline | 5 | U11 · Sequence, repeating the save | 27 and 28 |
| U03 · State machine | 6 and 7 | U11b · Sequence, worker lease and publication | 29 |
| U03b · State machine, reference version preparation | 8 | U11c · Sequence, race between deletion and a late result | 30 |
| U03c · State machine, recording and saving in the browser | 9 | U12 · Sequence, listening to two sources | 31 and 32 |
| U03d · State machine, deletion life cycle | 10 | U12b · Sequence, external explanation and local fallback | 33 |
| U04 · Class, evidence core | 11 and 12 | U13 · Communication | 34 and 35 |
| U04b · Class, reference and mapping | 13 | U14 · Interaction overview | 36 and 37 |
| U04c · Class, history, idempotency key and deletion | 14 | U15 · Timing | 38 and 39 |
| U05 · Object | 15 and 16 | E01 · Entity–relationship, evidence chain | 40 and 41 |
| U06 · Package | 17 and 18 | E02 · Data flow, external explanation boundary | 42 and 43 |
| U07 · Component | 19 and 20 | E03 · Entity–relationship, physical schema 1/2 | 44 |
| U08 · Composite structure | 21 and 22 | E03b · Entity–relationship, physical schema 2/2 | 45 |

### U01 · Use case

**Which task can I do on which device?**

Figures 1 and 2 show the same event from two angles. The technical drawing divides the VocalScope boundary into two regions. The "Desktop only" region contains selecting or uploading a reference, recording while watching the live trace, and saving the attempt. The "Desktop and mobile" region contains opening the history, requesting an analysis and following its state, listening to a clip, A/B comparison, the progress summary and deletion. The visitor only creates an account and signs in. Every private operation of the recording owner includes Verify the session through «include». The identifiers in the ellipses show the requirement met. For example, Listen to the clip meets FR-06.

Listen to the reference clip is added to Listen to the clip through «extend» only when there is a valid mapping, and Read the factual explanation only when there is a valid measurement. If no mapping can be established, the user still listens to their own clip. The external explanation service takes part only in Generate explanation, and if the service is absent, the local explanation takes over. The scheduler purges active copies within 24 hours at most and drops backups within 30 days at most.

![Use cases of the visitor, recording owner, external service and scheduler, divided into device regions](tasarim/uml/01.svg)

Figure 1. Use cases of the visitor, recording owner, external service and scheduler, divided into device regions

![What recording, review and listening look like on the desktop and on the phone](tasarim/sunum/01.svg)

Figure 2. What recording, review and listening look like on the desktop and on the phone

### U02 · Activity

**How do I get from a recording to listening to a clip?**

Figures 3 and 4 show the same event from two angles. The technical drawing is read through four swimlanes: Browser, API, Worker and Stores. In the interruptible region "Recording in progress", the PCM stream forks, and sound accumulation and the live trace run at the same time. The event "Finish and save" or "microphone lost" interrupts the region. The browser encodes the WAV file, generates the idempotency key K and sends `POST /attempts` with `Idempotency-Key: K`. The API writes the sound and the attempt row in one transaction and D1 becomes durable. After a 201 or 200 response, the user sees D1 in the history, selects the interval [24000, 24800) ms and listens with `GET …/clip/audio`.

On a network error or a 503 response, the browser retries with the same K, so a second attempt is not created. On a 401 response, sign-in is requested and the submission continues with the same K. A 409 indicates a conflict, and 413, 415 and 422 indicate a permanent error. If permission is denied or no device is present, the state is written out and the user returns to the history. An analysis enters the queue with a 202 only if requested. U02b shows the pipeline in the worker separately.

![Activity from a recording to listening to a selected clip across the browser, API, worker and stores](tasarim/uml/02.svg)

Figure 3. Activity from a recording to listening to a selected clip across the browser, API, worker and stores

![From microphone permission to listening to one's own voice without choosing a target or finding](tasarim/sunum/02.svg)

Figure 4. From microphone permission to listening to one's own voice without choosing a target or finding

### U02b · Activity · Analysis worker pipeline

**How does the worker compute an analysis and when does it publish?**

In Figure 5, read from left to right, the worker claims the pending A2 version of D1 with `FOR UPDATE SKIP LOCKED` and takes a 60-second lease. If present, the analysis's reference branch is claimed in the same transaction with the same lease token. The worker fetches the D1 sound from the `attempt-audio` area and decodes it to mono PCM with ffmpeg. At the fork, three branches run in parallel: pitch measurement with librosa pYIN at 10 ms steps, speech measurement with Silero VAD and syllable nuclei, and, if there is a reference, mapping. The mapping uses the R1 melody prepared beforehand in U03b and finds the local delay from two anchors, for example +220 ms. After the join, the evidence windows and measurements are built, and units and intervals are verified. The result is written in a single database transaction, only if the `lease_token` matches and the source has not been deleted.

If the measurement is insufficient, the version becomes `insufficient` and carries the gap reasons. If the publication condition does not hold, the transaction is rolled back and the result is discarded. A transient processing error returns the job to pending if `ANALYSIS_MAX_AGE` (default 30 min, measured from `queued_at`) has not expired. If the time has expired or the error is permanent, the version becomes `failed`.

![Analysis worker pipeline: lease, parallel measurement, mapping and conditional publication](tasarim/uml/02b.svg)

Figure 5. Analysis worker pipeline: lease, parallel measurement, mapping and conditional publication

### U03 · State machine

**What can I do if my review seems pending, complete or insufficient?**

Figures 6 and 7 show the same event from two angles. In the technical drawing, the A2 analysis version of D1 starts as pending (`pending`). The worker takes the job with `claim` and takes a 60-second lease, which is extended every 20 seconds. In the composite state processing (`processing`), the sound is decoded, measured, mapped if there is a reference, and published, in that order. For publication, the lease token must match and the source must not have been deleted. In this state the version becomes ready (`ready`) or measurement-insufficient (`insufficient`). If the source has been deleted, the result is discarded. The reference branch in the orthogonal region carries its own state. For example, if R1 is deleted while being processed, the branch fails with the code `reference_unavailable`, while D1's own sound results are published.

When the lease expires and `ANALYSIS_MAX_AGE` has not been exceeded, the version stays in processing and another worker can take it directly with a new lease token. If the limit has been exceeded, the sweeper marks the version as failed with the code `processing_timed_out`. On a permanent processing error, `processing_failed` or `audio_unreadable` is written. None of these states affects the stored sound. When the user queries an old job, it is read-only and does not open a new analysis. Removing a private reference does not delete the ready result of the user's own sound.

![States of the analysis version: lease, publication condition and the orthogonal region of the reference branch](tasarim/uml/03.svg)

Figure 6. States of the analysis version: lease, publication condition and the orthogonal region of the reference branch

![The same recording being listenable in ready, insufficient and failed results](tasarim/sunum/03.svg)

Figure 7. The same recording being listenable in ready, insufficient and failed results

### U03b · State machine · Reference version preparation

**When is a reference with instruments that I uploaded ready for comparison?**

In Figure 8, a reference version opened with the 202 response of the `uploadReference` request is followed. The version starts in the Uploaded (`pending`) state. When the worker takes the lease, in the Preparing (`processing`) state the file's container, codec and duration are verified. For a valid file, the vocal melody is extracted directly from the mix with instruments using RMVPE. Vocal separation with htdemucs is an optional intermediate step that is turned on only in evaluation. Segmentation separates the valid segments and the gaps labelled with a reason (`silent`, `instrumental`, `vocal_uncertain`). For example, if [40000, 40800) ms is a valid segment in R1, the version becomes ready and its melody is fixed. If there is no valid segment at all, the version becomes measurement-insufficient.

If the file cannot be read, the version fails with `audio_unreadable`. If the recording owner deletes the private reference, the version moves to Deleted whatever state it is in. Access is closed, and the comparisons and summary supports tied to it are withdrawn. A catalogue source cannot be deleted by the user. A repeated upload with the same `Idempotency-Key` returns the same version.

![Reference version preparation: validation, melody with RMVPE, segmentation and deletion](tasarim/uml/03b.svg)

Figure 8. Reference version preparation: validation, melody with RMVPE, segmentation and deletion

### U03c · State machine · Recording and saving in the browser

**I finished recording but the connection dropped; will my sound be lost?**

In Figure 9, the recording in a single tab is followed. From the Idle state, “Start recording” asks for microphone permission. A `getUserMedia` rejection is separated into permission denied or no device, and the user can return to their history. Once permission is granted, in the Recording in progress state, PCM is accumulated and the live trace is drawn. “Finish” moves to the composite state Unsaved audio. In this state, the WAV and the idempotency key K are kept in the tab, and a user who tries to leave the page is warned. In the Sending state, `POST /attempts` goes out with the same K. If the network drops, the Retryable state shows the “Retry to save” button. When the wait ends or the user presses the button, the same K is sent again and the server returns the same D1 with a 200.

If the microphone is cut during recording, the captured duration is shown in the Partial recording state. The user can save this part or leave it. A 401 response leads to the Session required state. After sign-in, through the history (H) state, the flow returns to Sending with the same K. A 409 conflict, and 413, 415 and 422, are shown as permanent errors.

![Recording and saving in the browser: permission, partial recording, sending with the same key and return after sign-in](tasarim/uml/03c.svg)

Figure 9. Recording and saving in the browser: permission, partial recording, sending with the same key and return after sign-in

### U03d · State machine · Deletion life cycle

**When I delete an attempt, where and when does it disappear completely?**

In Figure 10, the deletion of an attempt such as D2, or of a private reference, is followed. When the deletion is confirmed, the deletion tombstone is written, access is closed immediately and the related summaries become invalid. From this moment, a `GET` request gets a 404. A repeated deletion stays in the same state and again returns 204. The deletion tombstone writes `active_due_at = requested_at + 24 hours`. The worker's hourly cleanup loop processes all tombstones not yet erased and fills the `active_erased_at` field. `active_due_at` is only a warning threshold. The copy in the backups is dropped before the 30-day limit, because the oldest backup is kept for 28 days at most.

On a return from backup, the data is first loaded into an isolated area. The deletion ledger is reapplied, and old jobs and objects are cleaned. A source that has an entry in the ledger is deleted again, and its access stays closed. Access is opened only after these steps. A late analysis result that finishes during deletion is rejected by the publication condition in U03.

![Deletion life cycle: closing of access, the 24-hour and 30-day limits, return from an isolated backup](tasarim/uml/03d.svg)

Figure 10. Deletion life cycle: closing of access, the 24-hour and 30-day limits, return from an isolated backup

### U04 · Class · Evidence core

**Which audio recording proves a finding?**

Figures 11 and 12 show the same event from two angles. The technical drawing is read from top to bottom, from Account to Finding. The filled diamond is on the side of the whole. An Attempt carries exactly one AttemptAudio and zero or more Analysis versions. A version carries EvidenceWindows, an interval carries Measurements, and a measurement carries at most one Finding. The attributes are the camelCase counterparts of the SQL columns, for example `startMs: int` and `state: WorkState`. The constraint compartments write the rules: `{0 ≤ startMs < endMs ≤ attemptDurationMs}`, `{state = processing ⇔ leaseToken ≠ null}` and `{unit = unitOf(code)}`. In the example, finding B1 is tied to measurement M1, M1 to the interval [24000, 24800) ms, and the interval to the A2 version of D1.

An attempt interval is valid even without a reference mapping. The reference fields are filled only when the branch in Figure 13 is opened. A finding in D1's old A1 version does not bind itself automatically to a measurement of the new A2 version, because each measurement belongs to the interval of its own version.

![Classes, multiplicities, operations and constraints of the evidence core](tasarim/uml/04.svg)

Figure 11. Classes, multiplicities, operations and constraints of the evidence core

![Returning from a 220 ms transition finding to the listenable interval in the first recording](tasarim/sunum/04.svg)

Figure 12. Returning from a 220 ms transition finding to the listenable interval in the first recording

### U04b · Class · Reference and mapping

**How are different seconds of the song and the attempt tied to the same transition?**

In Figure 13, the reference side of the evidence core is elaborated. The boxes with dashed borders are the classes elaborated in Figure 11. The `kind` value of ReferenceSource determines the owner: `{kind = catalog ⇒ owner = null}` and `{kind = uploaded ⇒ owner ≠ null}`. Every source has one or more ReferenceVersions. Each version carries ReferenceTrackSegments on its own clock, and each segment contains either a PitchFrame sequence or a gap reason. An Analysis opens at most one AnalysisReferenceInput. This branch stores two independent anchors and provides the operations `toReferenceMs` and `localDelay`. In the example, the anchors are 23900 and 39900 ms. When the transition is at 24220 ms in the attempt and at 40000 ms in the reference, the local difference is (24220 − 23900) − (40000 − 39900) = +220 ms.

The «dataType» boxes below are value objects with no identity. MsInterval defines the half-open interval, Semitones the key shift, Cents the difference from the target, and PitchFrame a single pitch frame. When −2 semitones is selected, the target frequency is multiplied by 2^(−2/12). Even if the reference branch is deleted, the AnalysisTrackSegments and the user's own sound measurements remain, because they are tied to the analysis version and not to the branch.

![Reference source, version, track segments and the two-clock mapping branch](tasarim/uml/04b.svg)

Figure 13. Reference source, version, track segments and the two-clock mapping branch

### U04c · Class · History, idempotency key and deletion

**Which records trace the history summary, a repeated request and a deleted recording?**

In Figure 14, three supporting structures tied to the evidence core are shown. HistorySummary holds an owner's direction within the same group of target, passage, key, measure, method and uncertainty profile: toward, away, stable or mixed. SummaryEvidence carries a single finding and the distance to the target from each supporting attempt. The constraint `{count(distinct attemptId) ≥ 3}` ties the trend to at least three separate attempts. IdempotencyRecord builds its primary key from the quadruple of owner, operation, scope and key. `match(digest)` gives the first result for the same digest, a conflict for a different digest, and 404 for a deleted result. DeletionTombstone remains after the source's row is deleted and holds the cleanup dates: `activeDueAt ≤ requestedAt + 24 h` and `backupDueAt ≤ requestedAt + 30 d`. For example, if D2 is deleted, the summary header becomes invalid in the same transaction and no trend is shown with the two remaining supports.

In an analysis request, the key's scope is the attempt, and in recording and reference upload it is the account. When the source is deleted, the request digest is emptied and `retiredAt` is written. A late repetition with the same key cannot open a new record.

![Classes of the history summary, idempotency key and deletion tombstone](tasarim/uml/04c.svg)

Figure 14. Classes of the history summary, idempotency key and deletion tombstone

### U05 · Object

**If the same sound is analysed twice, how many attempts appear in my history?**

Figures 15 and 16 show the same event from two angles. An object diagram is a snapshot of a moment. Each underlined box is an object, and sample values sit in its slots. K1 has three separate attempts named D1, D2 and D3. The single sound S1 of D1 is tied to versions A1 and A2. A2 rests on reference version R1 with `semitones = −2`. W1 maps the interval [24000, 24800) ms on the attempt clock to [40000, 40800) ms on the reference clock. M1 measures `transition_delay = 220 ms` and B1 rests on this measurement. In the reader visual, on the left, two review notes attach to a single sound strip, and on the right, a second reading adds a second sound strip.

The trend count counts separate attempts. D1 is counted once even with its two versions. Even with three recordings, if the goal, passage and key compatibility or listenable evidence are missing, no trend is shown.

![Three attempts and the two analysis versions of D1: objects with sample values](tasarim/uml/05.svg)

Figure 15. Three attempts and the two analysis versions of D1: objects with sample values

![Two review notes on one reading, or two separate readings](tasarim/sunum/05.svg)

Figure 16. Two review notes on one reading, or two separate readings

### U06 · Package

**How are the recording, review and history in the rehearsal notebook connected?**

Figures 17 and 18 show the same event from two angles. The technical drawing shows the code packages: web in the browser, api on the server, worker as a separate process, shared as the common package, and infra holding the deployment files. Dashed arrows are dependencies. «import» also makes the imported names visible in the receiving package, while «access» uses them only inside that package. Within api, the dependency points inward: http uses application, application uses domain and ports, and adapters use ports. domain depends on no framework, database or network package and uses only the shared model value types. The Recording, Review and History pages in the reader visual are in the web.routes package and use the same contract through the same API client.

The port interfaces are in the shared `shared.ports` package. api and worker import this package, and worker never depends on the api package and does not see the application services. Because shared.contracts is generated from the `openapi.yaml` file, the browser and the server use the same paths and schemas. When the actor listens again to the reading before “today”, their own recording and duration measurement stay in the local system.

![Code packages, «import» and «access» dependencies, and the inward dependency rule](tasarim/uml/06.svg)

Figure 17. Code packages, «import» and «access» dependencies, and the inward dependency rule

![Tracing a line across the recording, review and history pages](tasarim/sunum/06.svg)

Figure 18. Tracing a line across the recording, review and history pages

### U07 · Component

**What can I examine if the external explanation service does not respond?**

Figures 19 and 20 show the same event from two angles. In the technical drawing, the ball is the provided interface and the half circle is the required interface. The place where the two meet is the connector, and the squares on the boundary are ports. The browser application receives the REST `/api/v1` operations through IAttemptAPI and the byte-range clip sound through IClipStream. The API services and the analysis worker receive the IAttemptRepository, IJobQueue and IObjectStore interfaces from the PostgreSQL and Garage adapters. The API subsystem consists of the components AttemptService, ReferenceService, AnalysisService, ClipService, ComparisonService, SummaryService, DeletionService and ExplanationService. The IExplanationProvider required by ExplanationService is provided by two components: AnthropicAdapter and LocalTemplate. If the 320 ms pause measurement of the second reading of the line is ready, then even when the external service is silent, LocalTemplate builds the factual sentence from this measurement and the clip plays from IClipStream. The 280 ms pause of the first reading is in section 3.

If the external service is off or no verified response arrives within 4 seconds, the local template takes over. If the measurement is also insufficient, the explanation shows only the reason label. The recording and playback path is not affected by this.

![Subsystems, named interfaces and the local fallback for the external explanation](tasarim/uml/07.svg)

Figure 19. Subsystems, named interfaces and the local fallback for the external explanation

![Examining a pause from its measurement and one's own sound when the service is interrupted](tasarim/sunum/07.svg)

Figure 20. Examining a pause from its measurement and one's own sound when the service is interrupted

### U08 · Composite structure

**How are the places in the song where the vocal is audible and where it cannot be selected told apart?**

Figures 21 and 22 show the same event from two angles. In the technical drawing, the outer frame is the AnalysisWorker class. The typed ports on the edge (jobPort, storePort, dbPort) delegate the job, the sound and the result to the parts inside. The names on the connectors show the data flowing. decoder produces PCM. For your own sound, pitch produces a PitchFrame sequence with librosa pYIN and GapSegments for the unmeasurable parts. The melody part runs only in the reference-preparation job and writes the target PitchFrame sequence it extracts with RMVPE to the `reference_track_segments` table. In an analysis job, aligner reads this prepared melody through dbPort, maps it with two anchors and produces Alignment and Measurement. A reference part where the vocal cannot be distinguished becomes a `vocal_uncertain` gap. In the reader visual, the goal line is cut there, while your own sound stays listenable.

The separator part has multiplicity [0..1] and is absent on the default path. htdemucs runs as a candidate only in evaluation. Before publishing a result, publisher re-checks the lease and that the source has not been deleted, and the result of a late job is not published.

![Ports, parts and the data flowing between parts of the analysis worker](tasarim/uml/08.svg)

Figure 21. Ports, parts and the data flowing between parts of the analysis worker

![A passage where the vocal can be selected and a passage where the goal line is cut](tasarim/sunum/08.svg)

Figure 22. A passage where the vocal can be selected and a passage where the goal line is cut

### U09 · Deployment

**In which environment does my sound stay, and how is it opened from my account?**

Figures 23 and 24 show the same event from two angles. In the technical drawing, the three-dimensional boxes are nodes. The desktop and mobile browser resolve the domain name in DNS and connect only to Caddy over HTTPS on port 443. Ubuntu 26.04 LTS runs on a Hetzner Cloud CPX42 server, and Docker Engine and Compose run on top of it. On the edge network, caddy forwards the request to api. api, worker, postgres, garage and backup are on the internal network. The «artifact» boxes show the running images and files: the static web bundle in caddy, the API image and the Alembic migrations in api, and the worker image in worker. Private sound stays only in garage. The protected sound store in the reader visual is this container.

Two paths go out. Outbound access is open only to containers attached to the `egress` network. backup writes the backups and the append-only deletion ledger to the Storage Box over SFTP; the oldest backup is 28 days at most and stays under the 30-day limit. api sends only the allow-listed numbers to the Anthropic API over HTTPS. Sending a sound link to another account does not transfer the right of access to the sound. That the domain works with a real client is proved in release acceptance.

![Docker Compose deployment on a single VPS, networks and remote nodes](tasarim/uml/09.svg)

Figure 23. Docker Compose deployment on a single VPS, networks and remote nodes

![A view from the browser of the personal sound store and the measures that can go out](tasarim/sunum/09.svg)

Figure 24. A view from the browser of the personal sound store and the measures that can go out

### U10 · Profile

**Which entity carries private sound, and which requires listenable evidence?**

Figures 25 and 26 show the same event from two angles. The «profile» VocalScope package on the left of the technical drawing defines four stereotypes. The solid line with a filled triangle is an extension and shows which metaclass the stereotype extends. PrivateAudio, Evidence and Versioned extend UML::Class, while Sensitive extends UML::Property. The tag definitions are written with their type and default value, for example `retentionActive: Duration = 24 h` and `retentionBackup: Duration = 30 d`. The Data Model profile on the right applies it with «apply». AttemptAudio is marked «PrivateAudio», ReferenceVersion «PrivateAudio, Versioned», Analysis «Versioned» and Finding «Evidence». In the reader visual, the lock corresponds to PrivateAudio and the headphones to Evidence.

A finding opened with the headphones must be tied to a recording interval and an analysis version, as `requiresWindow = true` and `requiresVersion = true` require. The lock on private sound requires that ownership and a valid session be checked at every playback.

![The VocalScope profile, tag definitions and their application to the data model](tasarim/uml/10.svg)

Figure 25. The VocalScope profile, tag definitions and their application to the data model

![Reaching ownership and source from the lock and headphones icons](tasarim/sunum/10.svg)

Figure 26. Reaching ownership and source from the lock and headphones icons

### U11 · Sequence · Repeating the save

**If the save response did not reach me, what happens when I press again?**

Figures 27 and 28 show the same event from two angles. The sequence diagram is read from top to bottom. UploadQueue sends the sound with `Idempotency-Key: K`. The API first resolves the session. Then it takes the sound into the `tmp-uploads` area, computes the content digest Digest1 and verifies the sound by decoding it. The fragment shows a single database transaction. This transaction writes the repeat record, the attempt D1 and the sound row, copies the sound to the `attempt-audio` area and makes the records visible together. The 201 response is lost. A repetition with the same K and the same sound finds the record under lock and returns the same D1 with a 200.

If a different sound is sent with the same key, a 409 `idempotency_conflict` is returned. If D1 has been deleted, the repetition gets a 404 and no new attempt is opened. With two identical concurrent requests, the second waits at the uniqueness constraint and gets the same D1 when the first is finalized. A size, format or decoding error gets a 413, 415 or 422 and nothing durable is written. A new key produced in a new reading opens a separate attempt.

![Repeat key, a single database transaction and the same D1 after a lost response](tasarim/uml/11.svg)

Figure 27. Repeat key, a single database transaction and the same D1 after a lost response

![The first reading seen once in the history after the connection was cut](tasarim/sunum/11.svg)

Figure 28. The first reading seen once in the history after the connection was cut

### U11b · Sequence · Worker lease and publication

**If a worker gets stuck, is the analysis published twice?**

In Figure 29, four lifelines are followed: Garage, Worker 1, PostgreSQL and Worker 2. Worker 1 looks for the first pending job every 2 seconds with `FOR UPDATE SKIP LOCKED`. It writes `lease_token = T1` to the A2 row and takes a 60-second lease. While working, it renews the lease under the same token condition. If Worker 1 stalls, the lease expires and Worker 2 leases the same row with T2. Publishing the result is a single transaction. This transaction takes the locks in the order owner, attempt and analysis. Then it checks the lease and that the attempt has not been deleted. The evidence rows and the `ready` state become visible with the same `COMMIT`.

Worker 1, returning late, finds 0 rows with `WHERE lease_token = T1`, rolls back its transaction and discards the result. This way two results of the same analysis cannot arise. If `ANALYSIS_MAX_AGE` runs out, the job ends as `failed` with `processing_timed_out`, and no half-finished evidence is visible.

![Lease token, an expired lease and evidence publication in a single transaction](tasarim/uml/11b.svg)

Figure 29. Lease token, an expired lease and evidence publication in a single transaction

### U11c · Sequence · Race between deletion and a late result

**Does an attempt I deleted come back with an analysis that finishes at that moment?**

The `par` fragment in Figure 30 shows two transactions: the owner's `DELETE /attempts/D1` request and the worker's publication transaction. Both start at the same time and ask for locks in the same order: account, the D1 attempt, the A2 analysis. So one of them waits and no deadlock occurs. The `alt` fragment separates the two outcomes. If the deletion is finalized first, the worker sees the deletion tombstone and rolls back its transaction. If the publication is finalized first, the deletion transaction removes the new result from access as well. In the same transaction, the deletion transaction writes the deletion tombstone, removes the summary headers and retires the repeat records with `retired_at`.

After the deletion, a `GET …/clip` request gets a 404, and this response is identical to the response for a non-existent resource. If the owner repeats the deletion, they get 204, and if another account attempts the same deletion, it gets 404. Physical cleanup is completed within 24 hours at most, and backup cleanup within 30 days at most.

![The same lock order, two outcome branches and 404 and 204 after deletion](tasarim/uml/11c.svg)

Figure 30. The same lock order, two outcome branches and 404 and 204 after deletion

### U12 · Sequence · Listening to two sources

**Why is the same note transition at a different second in the two players?**

Figures 31 and 32 show the same event from two angles. In the technical drawing, ClipPlayer requests `GET /attempts/D1/clip?analysisId=A2&findingId=B1`. The API reads the chain from the finding to the attempt in a single query: B1, M1, the evidence window, A2 and D1. The query is tied to the owner resolved from the session and to a source that has not been deleted. The response contains [24000, 24800) ms for D1, [40000, 40800) ms for R1 and the +220 ms measurement. The sound addresses are API paths. Each `clip/audio` request comes separately with `source=attempt` or `source=reference`. Authorization is re-checked on every request, the byte range is read from Garage and the 206 response returns with `no-store`.

The reference clip starts at the second note. To hear the sound before the transition too, the start can be moved back by 100 ms in both sources. If the row is not found, a 404 is returned, and this response is the same for another owner, a deleted source and a non-existent source. An invalid selection gets a 422 and an unsatisfiable byte range a 416. If access to the reference is withdrawn or the mapping is invalid, only the user's own clip plays.

![The finding chain query, two separate source clocks and re-checked 206 streams](tasarim/uml/12.svg)

Figure 31. The finding chain query, two separate source clocks and re-checked 206 streams

![Different starts for D1 and R1 and the +220 ms transition in the same passage](tasarim/sunum/12.svg)

Figure 32. Different starts for D1 and R1 and the +220 ms transition in the same passage

### U12b · Sequence · External explanation and local fallback

**What do I see if the external explanation is late or says something wrong?**

In Figure 33, ExplanationService builds the explanation according to one of three cases. If the external service is off, LocalTemplate produces the local sentence and the number of external requests is zero. If the measurement is insufficient, only the reason label returns. If the service is on and the measurement is valid, AllowList builds a new payload: `{"goalCode":"note_transition","transitionDelay":{"value":220,"unit":"ms"}}`. AnthropicAdapter sends this payload to the Messages API with structured output (`output_config.format`, JSON schema) and a 4-second time limit. If the measure type, sign, unit and value of the response match M1, the explanation is shown with the state `verified_external`. The product still adds the interval text and the clip link.

If verification fails, the response exceeds 4 seconds, a 5xx is returned or the connection is cut, the same local sentence is shown with the state `local`. No sound, reference content, transcript, free text, file name, time interval, identifier or link enters the payload. Recording and playback do not wait for the external call.

![Allow-listed payload, structured external response and local fallback](tasarim/uml/12b.svg)

Figure 33. Allow-listed payload, structured external response and local fallback

### U13 · Communication

**What happens if another account opens a private clip link?**

Figures 34 and 35 show the same event from two angles. The numbers in the technical drawing give the call order. ClipPlayer sends the request to ClipController. In step 1.1, SessionGuard resolves the session. In step 1.2, OwnershipQuery loads the chain, and in step 1.2.1, AttemptRepository performs the SQL join. In step 1.3, the clip is built. In the sound request, 2.1 re-checks authorization, and steps 2.2 and 2.2.1 read the byte range from Garage through ObjectStoreAdapter.

In step 1.1a, if there is no session, a 401 is returned and the user is asked to sign in. In step 1.2a, another owner, a deleted source and a non-existent source get the same 404 body. This way the existence of D1 is not revealed.

![Numbered messages for the session, the ownership chain and the store read](tasarim/uml/13.svg)

Figure 34. Numbered messages for the session, the ownership chain and the store read

![What the owner and another account see when they open the same sound link](tasarim/sunum/13.svg)

Figure 35. What the owner and another account see when they open the same sound link

### U14 · Interaction overview

**How do I get from a single recording to listening to two attempts and to the history summary?**

Figures 36 and 37 show the same event from two angles. The technical drawing is an activity flow whose nodes are interactions. `ref` frames refer to the detailed sequence plates, while `sd` frames show a short interaction in place. The flow starts with U11. If an analysis is requested, the browser gets a 202 and reads the state in a loop, while the worker runs U11b. If the result is ready and there is a finding, U12 opens, followed by U12b if requested. Otherwise the selected interval is listened to.

If two attempts are selected, `GET /comparisons` gives the A/B clips. If there are at least three separate compatible attempts with the same goal and passage, `GET /history/summary` opens. If the changes stay within the uncertainty, the result is stable. If deletion is confirmed, U11c runs and the flow ends.

![Flow of the interactions for saving, analysis lease, listening, explanation, A/B, summary and deletion](tasarim/uml/14.svg)

Figure 36. Flow of the interactions for saving, analysis lease, listening, explanation, A/B, summary and deletion

![From one sound clip to two readings and an evidenced progress summary](tasarim/sunum/14.svg)

Figure 37. From one sound clip to two readings and an evidenced progress summary

### U15 · Timing

**How is the delay of the live trace separated from the deviation of the moment I listen to?**

Figures 38 and 39 show the same event from two angles. The top frame of the technical drawing follows a single sound event on five timelines. The delay consists of the following steps: an input buffer of about 20 ms, a 42.7 ms pitch window of 2048 samples at 48 kHz, a computation under 5 ms, an rAF wait of 16.7 ms at most and a presentation of about 33 ms. The total is about 120 ms. The acceptance criterion is not this single example: in each desktop profile, at least 100 events are required with p95 ≤ 300 ms (KAB-03, NFR-01). The bottom frame shows the D1 file clock. The 24000 ms label opens at 24080 ms, and the 80 ms deviation is within the 150 ms limit.

An eligible event that is not visible stays in the denominator of the live test and counts as a failure. The playback criterion is that the absolute deviation does not exceed 150 ms in at least 95% of events (KAB-06, NFR-02). The +220 ms note transition difference at 24220 ms is a separate measurement, not a playback error.

![A single event's live trace delay of about 120 ms and the 80 ms playback deviation on the D1 file clock](tasarim/uml/15.svg)

Figure 38. A single event's live trace delay of about 120 ms and the 80 ms playback deviation on the D1 file clock

![Reading the live drawing of about 120 ms and the +80 ms playback deviation separately](tasarim/sunum/15.svg)

Figure 39. Reading the live drawing of about 120 ms and the +80 ms playback deviation separately

### E01 · Entity–relationship · Evidence chain

**Through which records do I get back to my own sound from a finding?**

Figures 40 and 41 show the same event from two angles. The technical drawing gives the evidence chain of the physical schema in crow's-foot notation. Each table has column names, SQL types and the markers PK, FK, UK and NN. FK columns with the same number form a single composite foreign key. For example, `window_id`, `owner_id`, `attempt_id` and `analysis_id` in the `measurements` table together link to one `evidence_windows` row. So a measurement cannot be written into the interval of another owner, attempt or analysis. The orange path follows the KAB-24 query: from the +220 ms measurement in D1's A2 analysis to the person's interval [24000, 24800) ms, from there to the A2 analysis, the original sound, the D1 attempt and the account.

The reference branch is optional. There is at most one `analysis_reference_inputs` row per analysis, and this row links to the R1 version. The four `reference_*` fields of the interval are either all empty or all filled. In the example, these fields carry the clip [40000, 40800) ms of R1. Even if the reference is deleted, the orange path does not get shorter, and the person's own clip and measurement stay accessible.

![Composite keys of the finding, measurement, interval, analysis, sound, attempt and account tables, and the KAB-24 query path](tasarim/uml/E01.svg)

Figure 40. Composite keys of the finding, measurement, interval, analysis, sound, attempt and account tables, and the KAB-24 query path

![Returning from the +220 ms finding to one's own sound with recording slips](tasarim/sunum/E01.svg)

Figure 41. Returning from the +220 ms finding to one's own sound with recording slips

### E02 · Data flow · External explanation boundary

**What information is shared while an explanation about my own sound is being written?**

Figures 42 and 43 show the same event from two angles. The technical drawing is a level 1 data flow in Gane–Sarson notation, and the dashed frame is the VocalScope trust boundary. Only two flows cross the boundary with the external service. The outgoing flow leaves process 3.0 and carries only the goal code and one measure field: `{"goalCode":"note_transition","transitionDelay":{"value":220,"unit":"ms"}}`. The incoming flow is the suggested text in JSON format. The payload is rebuilt in process 2.0 with the goal code, measure name and unit from the DS3 allow-list catalogue. The sound of the D1 attempt stays in the DS2 Garage store, and process 6.0 serves the sound from the same origin only as an authorized clip.

The suggested text is compared with the measure sent in process 4.0. A text whose value or direction contradicts it is discarded, and the local template in 5.0 produces the explanation from its own measurement. A 4-second timeout, an error and a switched-off service also fall to 5.0. The DS4 audit log stores no content, only anonymous counters of acceptance, rejection and fall-through.

![Flows of the allowed payload crossing the trust boundary, the verified or discarded response, the local template and the authorized clip](tasarim/uml/E02.svg)

Figure 42. Flows of the allowed payload crossing the trust boundary, the verified or discarded response, the local template and the authorized clip

![The envelope going out and the information that stays in the personal record](tasarim/sunum/E02.svg)

Figure 43. The envelope going out and the information that stays in the personal record

### E03 · Entity–relationship · Physical schema 1/2

**Are all tables and relations of the installed schema the same as in the report?**

Figures 44 and 45 show all 18 tables of the PostgreSQL schema with all their columns. Because the tables do not fit on one page in readable type, they are divided into two plates. Figure 44 contains the 11 tables in the identity, catalogue, reference and attempt-analysis regions. The multiplicities at the crow's-foot ends are derived from SQL: a mandatory FK gives 1 at the parent end, and a nullable FK gives 0..1. If the FK columns cover a key of the child, the child end is 0..1. `attempts` and `attempt_audio` are exactly one-to-one through a deferred reverse FK. In the KST-01 review, the two plates are compared row by row with the table definitions of the installed schema.

Because the drawing is generated by reading the columns from the schema, a column or FK added to the schema enters the plate automatically. If a name not in the schema is requested to be drawn, the generation fails. For example, the `email`, `password_hash` and `password_changed_at` columns added to the `accounts` table for authentication appear here.

![Physical schema 1/2: all columns and relations of the identity, catalogue, reference and attempt-analysis tables](tasarim/uml/E03.svg)

Figure 44. Physical schema 1/2: all columns and relations of the identity, catalogue, reference and attempt-analysis tables

### E03b · Entity–relationship · Physical schema 2/2

**How do the evidence, history and operations tables connect to the rest of the schema?**

In Figure 45, the 7 tables in the evidence, history and operations regions are shown. The tables with dashed frames are only the primary keys of the targets in Figure 44. For example, because `findings.measurement_id` is unique, at most one finding rests on a measurement. The primary key of `summary_evidence` (`summary_id`, `attempt_id`) prevents two supports being written from two analyses of the same attempt.

Three identifiers are deliberately not FKs. `deletion_tombstones.resource_id` holds the deleted attempt or reference, and `idempotency_records.scope_id` and `result_id` hold the account, attempt or result identifier depending on the operation type. Because they must remain after the physical row is deleted, these fields are not tied to a table. Ownership is enforced in these tables by the `owner_id` FK and the operation rule.

![Physical schema 2/2: all columns and relations of the evidence, history and operations tables](tasarim/uml/E03b.svg)

Figure 45. Physical schema 2/2: all columns and relations of the evidence, history and operations tables
