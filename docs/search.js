"use strict";

const form = document.getElementById("filters");
const rows = Array.from(document.querySelectorAll("tbody tr"));
const count = document.getElementById("result-count");
const pager = document.getElementById("pager");
const previous = document.getElementById("previous");
const next = document.getElementById("next");
const fields = ["brand", "manufacturer", "country", "year"];
const pageSize = 50;
let page = 0;

const fold = (text) => text.trim().normalize("NFKC").toLocaleLowerCase("en");
const params = new URLSearchParams(location.search);
for (const name of fields) {
  const field = form.elements.namedItem(name);
  if (params.has(name)) field.value = params.get(name);
}

function update() {
  const [brand, manufacturer, country, year] = fields.map(
    (name) => fold(form.elements.namedItem(name).value),
  );
  const matches = rows.filter(({dataset}) =>
    fold(dataset.brand).includes(brand) &&
    fold(dataset.manufacturer).includes(manufacturer) &&
    (!country || fold(dataset.country) === country) &&
    (!year || dataset.year === year),
  );
  const start = page * pageSize;
  const visible = new Set(matches.slice(start, start + pageSize));
  for (const row of rows) row.hidden = !visible.has(row);
  const physical = matches.filter(({dataset}) => dataset.duplicate !== "true").length;
  const duplicates = matches.length - physical;
  const dupNote = duplicates ? ` (+ ${duplicates} lab duplicate${duplicates === 1 ? "" : "s"})` : "";
  count.textContent = matches.length
    ? `${physical} matching samples${dupNote} · showing ${start + 1}–${start + visible.size}`
    : "No samples match these filters.";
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
  queueMicrotask(update);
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
