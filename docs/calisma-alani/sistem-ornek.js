const toneOptions = document.querySelector(".tone-options");
const referenceLine = document.querySelector("#hedef-iz");
const chartDescription = document.querySelector("#muzik-aciklama");
const pitchReading = document.querySelector("#perde-sonucu");
const comparisonAudio = document.querySelector("#ornek-ses");

function updateTone() {
  const isLower = toneOptions.querySelector("input:checked").value === "lower";
  const audioSource = isLower ? "sesler/karsilastirma-pes.wav" : "sesler/karsilastirma-ozgun.wav";
  if (comparisonAudio.getAttribute("src") !== audioSource) {
    comparisonAudio.pause();
    comparisonAudio.setAttribute("src", audioSource);
    comparisonAudio.load();
  }
  referenceLine.classList.toggle("is-lower", isLower);
  referenceLine.setAttribute("d", isLower ? "M72 217H212V144H582" : "M72 170H212V85H582");

  const reference = isLower ? "196 hertzden yaklaşık 233 hertze" : "220 hertzden yaklaşık 262 hertze";
  chartDescription.textContent = `Hedef 24,00 saniyede ${reference} geçiyor. Kullanıcı 24,22 saniyede yaklaşık 233 hertze geçiyor. 24,40 ile 24,56 saniye arasında kullanıcı perdesi ölçülemiyor.`;
  pitchReading.textContent = isLower
    ? "2 yarım ses pes seçildiğinde, ikinci notada yaklaşık 0 cent."
    : "Özgün tonda, ikinci notada yaklaşık −200 cent.";
}

toneOptions.addEventListener("change", updateTone);
updateTone();
toneOptions.hidden = false;
