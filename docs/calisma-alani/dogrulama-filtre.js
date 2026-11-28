"use strict";

const controls = document.getElementById("dv-controls");
const search = document.getElementById("dv-search");
const need = document.getElementById("dv-need");
const count = document.getElementById("dv-count");
const entries = Array.from(document.querySelectorAll(".dv-matrix details"));

function normalize(value) {
  return value.toLocaleLowerCase("tr")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replaceAll("ı", "i");
}

const searchable = entries.map(entry => ({
  entry,
  needs: entry.dataset.needs.split(" "),
  content: normalize(entry.textContent)
}));

function filter() {
  const terms = normalize(search.value).trim().split(/\s+/).filter(Boolean);
  let visible = 0;
  for (const { entry, needs, content } of searchable) {
    const matchesNeed = !need.value || needs.includes(need.value);
    entry.hidden = !(matchesNeed && terms.every(term => content.includes(term)));
    if (!entry.hidden) visible += 1;
  }
  count.textContent = visible
    ? `${visible} / ${entries.length} gereksinim gösteriliyor.`
    : "Bu filtrelerle eşleşen gereksinim yok.";
}

function resetFilters() {
  search.value = "";
  need.value = "";
  filter();
}

function revealLinkedEntry() {
  const target = document.getElementById(location.hash.slice(1));
  if (!(target instanceof HTMLDetailsElement) || !entries.includes(target)) return;
  if (target.hidden) resetFilters();
  target.open = true;
  target.scrollIntoView();
}

search.addEventListener("input", filter);
need.addEventListener("change", filter);
document.getElementById("dv-reset").addEventListener("click", () => {
  resetFilters();
  search.focus();
});
window.addEventListener("hashchange", revealLinkedEntry);
controls.hidden = false;
filter();
revealLinkedEntry();
