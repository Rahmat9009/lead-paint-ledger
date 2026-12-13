"use strict";

const form = document.getElementById("filters");
const rows = Array.from(document.querySelectorAll("tbody tr"));
const count = document.getElementById("result-count");
const pager = document.getElementById("pager");
const previous = document.getElementById("previous");
const next = document.getElementById("next");
const fields = ["brand", "manufacturer", "country", "year", "kind", "colour", "sample"];
const pageSize = 50;
let page = 0;

const fold = (text) => text.trim().replace(/\s+/g, " ").normalize("NFKC").toLocaleLowerCase("en");
const params = new URLSearchParams(location.search);
for (const name of fields) {
  const field = form.elements.namedItem(name);
  if (params.has(name)) field.value = params.get(name);
}

const named = document.getElementById("named");
const latest = document.getElementById("latest");
named.checked = params.get("named") === "1";
if (["year","sample","manufacturer"].some(key => params.get(key))) document.getElementById("research").open = true;

function update() {
  const [brand, manufacturer, country, year, kind, colour, sample] = fields.map(
    (name) => fold(form.elements.namedItem(name).value),
  );
  const matches = rows.filter(({dataset}) =>
    fold(dataset.brand).includes(brand) &&
    fold(dataset.manufacturer).includes(manufacturer) &&
    (!country || fold(dataset.country) === country) &&
    (!year || dataset.year === year) &&
    (!named.checked || dataset.named === "named") &&
    (!kind || fold(dataset.kind) === kind) &&
    fold(dataset.colour).includes(colour) &&
    fold(dataset.id).includes(sample),
  );
  const start = page * pageSize;
  const visible = new Set(matches.slice(start, start + pageSize));
  for (const row of rows) row.hidden = !visible.has(row);
  const physical = matches.filter(({dataset}) => dataset.duplicate !== "true").length;
  const duplicates = matches.length - physical;
  const dupNote = duplicates ? ` (+ ${duplicates} lab duplicate${duplicates === 1 ? "" : "s"})` : "";
  count.textContent = matches.length
    ? `${physical} matching sample${physical === 1 ? "" : "s"}${dupNote} · showing ${start + 1}–${start + visible.size}`
    : "No matching test found.";
  latest.replaceChildren();
  latest.hidden = !matches.length || !(brand || sample || country);
  if (!latest.hidden) {
    const top = matches[0];
    const n = matches.filter(r => r.dataset.date === top.dataset.date && r.dataset.duplicate !== "true").length;
    const bases = new Set(matches.filter(r => r.dataset.date === top.dataset.date).map(r => r.dataset.basis));
    const basis = bases.size > 1 ? "study or test" : top.dataset.basis;
    latest.append("Latest matching " + basis + " year · " + top.dataset.date + " · " + n +
      (n === 1 ? " physical sample. " : " physical samples. "));
    if (matches.length > n) latest.append("Earlier entries and repeats follow. ");
    const evidence = top.querySelector("details");
    if (brand && country && fold(top.dataset.brand).split(" (")[0] === brand &&
        evidence && evidence.querySelector("summary").textContent.includes("history")) {
      latest.append(evidence.cloneNode(true));
    }
  }
  const query = new URLSearchParams();
  for (const field of fields) {
    const value = form.elements.namedItem(field).value.trim();
    if (value) query.set(field, value);
  }
  if (named.checked) query.set("named","1");
  // Preserve a shareable URL on Pages without interrupting filtering on local file previews.
  if (location.protocol !== "file:") {
    const url = location.pathname + (query.size ? "?" + query : "");
    if (url !== location.pathname + location.search) history.replaceState(null, "", url);
  }
  previous.disabled = page === 0;
  next.disabled = start + pageSize >= matches.length;
  pager.hidden = matches.length <= pageSize;
}

form.addEventListener("submit", (event) => event.preventDefault());
form.addEventListener("input", () => {
  page = 0;
  update();
});
form.addEventListener("reset", () => {
  page = 0;
  setTimeout(update, 0);
});
previous.addEventListener("click", () => {
  page -= 1;
  update();
});
next.addEventListener("click", () => {
  page += 1;
  update();
});
update();
