"use strict";
(() => {
  const get = id => document.getElementById(id);
  const form = get("filters");
  const rows = Array.from(document.querySelectorAll("#records [data-id]"));
  const count = get("result-count");
  const previous = get("previous");
  const next = get("next");
  const named = get("named");
  const latest = get("latest");
  const fields = ["brand", "manufacturer", "country", "year", "kind", "colour", "sample", "report"];
  const field = key => form.elements.namedItem(key);
  const exactFields = new Set(["country","year","kind","report"]);
  const pageSize = 50;
  const fold = text => text.trim().replace(/\s+/g, " ").normalize("NFKC").toLocaleLowerCase("en");
  const consumer = !!get("suggestions");
  const countries = [...field("country").options].slice(1).map(o => o.value);
  const countryMatch = text => countries.find(c => fold(c) === fold(text));
  for (const row of rows) {
    const note = row.querySelector(".coverage");
    if (note) row.dataset.coverage = note.textContent;
  }
  const index = rows.map(({dataset:d}) =>
    [d.brand,d.manufacturer,d.country,d.year,d.kind,d.colour,d.id,d.report].map(fold));
  let page = 0;

  function restore() {
    const params = new URLSearchParams(location.search);
    for (const key of fields) field(key).value = params.get(key) || "";
    field("country").value = countryMatch(params.get("country") || "") || "";
    named.checked = params.get("named") === "1";
    page = Math.max(0, Math.floor(Number(params.get("page")) || 1) - 1);
    if (!consumer || named.checked || ["year","manufacturer","kind","colour","report"].some(key => params.get(key))) {
      get("research").open = true;
    }
    form.dispatchEvent(new Event("refresh"));
    update();
    if (consumer) {
      const state = history.state;
      for (const row of rows) {
        const details = row.querySelector("details");
        details.open = !!(state?.open?.includes(row.dataset.id) ||
          (!state?.open && row.dataset.id === field("sample").value));
      }
      if (state?.focus) {
        const row = rows.find(r => !r.hidden && r.dataset.id === state.focus);
        row?.querySelector("summary").focus({preventScroll:true});
      }
    }
  }

  function update(push = false) {
    const filters = fields.map(key => fold(field(key).value));
    const [brand,,country,,,,sample] = filters;
    const more = ["kind","colour","manufacturer","year","sample","report"].filter(k => field(k).value).map(k => field(k).value);
    if (named.checked) more.push("Named only");
    get("active").textContent = more.length ? " · " + more.join(", ") : "";
    const matches = rows.filter((row,i) =>
      (!named.checked || row.dataset.named === "named") &&
      filters.every((q,j) => !q || (exactFields.has(fields[j]) ? index[i][j] === q : index[i][j].includes(q))));
    const pages = Math.ceil(matches.length / pageSize);
    page = Math.min(page, Math.max(0, pages-1));
    const start = page * pageSize;
    const visible = new Set(matches.slice(start, start + pageSize));
    for (const row of rows) {
      const hidden = !visible.has(row);
      if (row.hidden !== hidden) row.hidden = hidden;
    }
    const physical = matches.filter(r => r.dataset.duplicate !== "true").length;
    const duplicates = matches.length - physical;
    const dup = duplicates ? " (+ " + duplicates + " lab duplicate" + (duplicates === 1 ? "" : "s") + ")" : "";
    count.textContent = matches.length
      ? physical.toLocaleString("en") + " matching sample" + (physical === 1 ? "" : "s") + dup +
        (pages > 1 ? " · showing " + (start + 1) + "–" + (start + visible.size) : "")
      : "No matching test found.";
    get("empty").hidden = !!matches.length;
    const retry = get("retry");
    const exact = consumer && countryMatch(brand);
    const name = exact || field("country").value;
    retry.href = "search.html" + (name ? "?" + new URLSearchParams({country:name}) : "");
    retry.textContent = (exact ? "Country match · " + exact + " — " : "") + "Browse all tested paints" +
      (name ? " in " + name : "");

    latest.hidden = !matches.length || !!sample || !brand;
    if (!latest.hidden) {
      const top = matches[0].dataset;
      const current = matches.filter(r => r.dataset.date === top.date && r.dataset.duplicate !== "true");
      const bases = new Set(current.map(r => r.dataset.basis));
      const basis = bases.size > 1 ? "study or test" : top.basis;
      latest.textContent = "Latest matching " + basis + " year · " + top.date + " · " + current.length +
        (current.length === 1 ? " physical sample." : " physical samples.") +
        (physical > current.length ? " Earlier entries and repeats follow." : "");
    }
    const coverage = get("coverage");
    const notes = new Set(matches.map(row => row.dataset.coverage).filter(Boolean));
    coverage.textContent = [...notes].join("\n");
    coverage.hidden = !notes.size;
    const query = new URLSearchParams(location.search);
    for (const key of [...fields, "named", "page"]) query.delete(key);
    for (const key of fields) {
      const value = field(key).value.trim();
      if (value) query.set(key, value);
    }
    if (named.checked) query.set("named","1");
    if (page) query.set("page",page+1);
    if (location.protocol !== "file:") {
      const url = location.pathname + (query.size ? "?" + query : "") + (location.hash || "");
      if (url !== location.pathname + location.search + (location.hash || "")) {
        if (push) history.pushState(null, "", url);
        else history.replaceState(null, "", url);
      }
    }
    previous.disabled = page === 0;
    next.disabled = page + 1 >= pages;
    get("page").textContent = "Page " + (page + 1) + " of " + pages;
    get("pager").hidden = pages <= 1;
    const table = document.querySelector("#records .scroll-table");
    if (table) table.hidden = !matches.length;
  }

  function changePage(delta) {
    page += delta;
    update(true);
    count.focus({preventScroll:true});
    count.scrollIntoView({block:"start"});
  }
  function reconcileReport() {
    const report = field("report").value;
    const country = field("country").value;
    if (report && country && !rows.some(r => r.dataset.country === country && r.dataset.report === report)) {
      field("report").value = "";
    }
  }
  form.addEventListener("submit", e => {
    reconcileReport();
    e.preventDefault();
    page = 0;
    update(true);
    count.focus({preventScroll:true});
    count.scrollIntoView({block:"start"});
  });
  form.addEventListener("input", e => {
    if (e.target === field("country") || e.target === form) reconcileReport();
    page = 0;
    update();
  });
  form.addEventListener("reset", () => {
    page = 0;
    setTimeout(update, 0);
  });
  previous.addEventListener("click", () => changePage(-1));
  next.addEventListener("click", () => changePage(1));
  if (consumer && location.protocol !== "file:") {
    const records = get("records");
    function remember(event) {
      const row = event.target.closest(".result");
      if (!row || row.hidden) return;
      const open = rows.filter(r => r.querySelector("details[open]")).map(r => r.dataset.id);
      history.replaceState({open, focus:row.dataset.id}, "");
    }
    records.addEventListener("toggle", remember, true);
    records.addEventListener("click", remember);
  }
  window.addEventListener("popstate", restore);
  restore();
})();
