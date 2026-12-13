"use strict";
(() => {
  const $ = (s, root = document) => root.querySelector(s);
  const all = (s, root = document) => [...root.querySelectorAll(s)];
  function el(tag, text, parent, cls) {
    const node = document.createElement(tag);
    node.textContent = text;
    if (cls) node.className = cls;
    parent.append(node);
    return node;
  }
  const path = location.pathname.split("/").pop() || "index.html";
  const header = $(".mast");
  const more = $(".more", header);
  document.addEventListener("click", event => {
    if (!more.contains(event.target) || event.target.closest("a")) more.open = false;
  });
  document.addEventListener("focusin", event => {
    if (!more.contains(event.target)) more.open = false;
  });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape" && more.open) {
      more.open = false;
      $("summary", more).focus();
    }
  });
  window.addEventListener("pageshow", () => { more.open = false; });
  const links = all(".mast a, .cross-link a, footer a");
  const currentPath = location.pathname.endsWith("/") ? $(".wordmark", header).pathname : location.pathname;
  const here = links.filter(a => a.pathname === currentPath);
  const parent = header.dataset.parent && new URL(header.dataset.parent, location.href).pathname;
  function markCurrent() {
    for (const a of links) a.removeAttribute("aria-current");
    const active = here.find(a => a.hash === location.hash && !a.closest("footer")) ||
      links.find(a => a.pathname === parent) || here[0];
    if (!active) return;
    active.setAttribute("aria-current", active.hash || parent ? "location" : "page");
    if (active.hash) {
      document.title = active.textContent + " | Lead Paint Ledger";
      for (const a of here) a.search = location.search;
    }
  }
  markCurrent();
  window.addEventListener("hashchange", markCurrent);
  window.addEventListener("pageshow", markCurrent);

  function controls(parent) {
    const bar = document.createElement("div");
    bar.className = "tools";
    parent.before(bar);
    return bar;
  }
  function filterText(parent, items, label, example = "") {
    const bar = controls(parent);
    const input = el("input", "", el("label", label, bar));
    input.type = "search";
    input.placeholder = example;
    let named;
    if (items.some(item => item.dataset.named)) {
      named = el("input", "", el("label", "Named brands only", bar, "check"));
      named.type = "checkbox";
      named.onchange = () => input.oninput();
    }
    const clear = el("button", "Clear", bar, "clear");
    const output = el("output", "", bar);
    const index = items.map(item => (item.dataset.search || item.textContent).toLowerCase());
    const groups = [...new Set(items.map(item => item.closest("#all-names .match")).filter(Boolean))];
    const claims = path === "label-vs-lab.html";
    if (claims) input.value = new URLSearchParams(location.search).get("q") || "";
    input.oninput = () => {
      const query = input.value.trim().toLowerCase();
      let count = 0;
      items.forEach((item,i) => {
        item.hidden = !index[i].includes(query) || (named?.checked && item.dataset.named !== "named");
        if (!item.hidden) count++;
      });
      for (const group of groups) group.hidden = !group.querySelector("tbody tr:not([hidden])");
      if (parent.matches(".scroll-table")) parent.hidden = !count;
      output.textContent = count ? count + (count === 1 ? " result" : " results")
        : "No matches. Try a shorter search or clear the filters.";
      if (claims && location.protocol !== "file:") {
        const url = new URL(location.href);
        if (input.value) url.searchParams.set("q", input.value);
        else url.searchParams.delete("q");
        history.replaceState(null, "", url);
      }
    };
    clear.onclick = () => {
      input.value = "";
      if (named) named.checked = false;
      input.oninput();
      input.focus();
    };
    input.oninput();
  }
  for (const [selector, label, example] of [
    ["#claims", "Search by brand, country, sample ID or label text", "Try Sun Gold, Philippines or PH-36"],
    ["#shortlist", "Search by brand or country"],
    ["#histories", "Search product histories by paint, colour or sample ID"],
    ["#pre-law", "Search by brand or country"],
    ["#screening", "Search by item description, item ID or location"]
  ]) {
    const table = $(selector + " .scroll-table");
    if (table) filterText(table, all("tbody tr",table), label, example);
  }
  const allNames = $("#all-names");
  if (allNames) filterText(allNames, all("tbody tr",allNames), "Search by brand or country");
  const matches = all("#cross-country .match");
  matches.forEach(item => {
    const title = $("summary",item);
    const [name,...rest] = title.textContent.split(" · ");
    title.textContent = name;
    el("span",rest.join(" · "),title,"sub");
    if (!rest[0].includes("manufacturer")) el("small","Identity unconfirmed", title);
  });
  if (matches.length) filterText(matches[0],matches,"Filter by name or country");

  const audit = $("#validation .scroll-table");
  if (!audit) return;
  const rows = all("tbody tr",audit);
  for (const pill of all(".status",audit)) {
    const value = pill.textContent;
    if (value.startsWith("matches")) pill.classList.add("ok");
    else if (!value.startsWith("not ")) {
      pill.classList.add("diff");
      if (!value.startsWith("differs")) pill.textContent = "Differs · " + value;
    }
  }
  const filters = controls(audit);
  const textFilter = el("input","",el("label","Filter reports",filters));
  textFilter.type = "search";
  const searchable = rows.map(row => row.textContent.toLowerCase());
  let mode = 0;
  function filterReports() {
    const query = textFilter.value.trim().toLowerCase();
    rows.forEach((row,i) => {
      const [report,ipen] = all(".status",row);
      const include = [true,report.matches(".ok"),report.matches(".diff"),!ipen.textContent.startsWith("not ")];
      row.hidden = !include[mode] || !searchable[i].includes(query);
    });
    const count = rows.filter(r=>!r.hidden).length;
    result.textContent = count + (count === 1 ? " report" : " reports");
    audit.scrollTop = 0;
  }
  textFilter.oninput = filterReports;
  ["All Reports","Matches","Differs","In Oct 2024 IPEN DB"].forEach((label,i) => {
    const btn = el("button", label, filters);
    btn.setAttribute("aria-pressed", i === 0);
    btn.onclick = () => {
      all("button",filters).forEach(b => b.setAttribute("aria-pressed",b===btn));
      mode = i;
      filterReports();
    };
  });
  const result = el("output",rows.length + " reports",filters);
})();

(() => {
  const names = document.querySelector("#names");
  if (!names) return;
  const brands = JSON.parse(names.textContent);
  const country = document.querySelector("#country");
  const input = document.querySelector("#brand");
  const form = input.form;
  const list = document.querySelector("#suggestions");
  const browse = document.querySelector("#browse");
  const regions = document.querySelectorAll(".atlas [data-country]");
  const panels = [...document.querySelectorAll("[data-overview]")];
  const countries = [...country.options].slice(1).map(o => o.value);
  const fold = value => value.trim().normalize("NFKC").toLowerCase().replace(/\s+/g," ");
  const exact = text => countries.find(c => fold(c) === fold(text));
  const slug = text => fold(text).replaceAll(" ", "-");

  function restoreHome() {
    const anchor = location.hash.slice(1);
    const params = new URLSearchParams(location.search);
    const oldCountry = countries.find(c => slug(c) === anchor);
    if (["timelines","cross-country","validation","methods"].includes(anchor) || oldCountry) {
      const file = ["validation","methods"].includes(anchor) ? anchor : "comparisons";
      location.replace(file + ".html" + location.search + location.hash);
      return;
    }
    country.value = exact(params.get("country") || "") || "";
    input.value = params.get("brand") || "";
    refresh(params.get('report'));
  }
  function refresh(report) {
    const selected = country.value;
    const example = brands.find(b => b.country === selected && b.example);
    input.placeholder = example ? "Try " + example.brand.split(" (")[0] : "Enter a brand or country";
    hide();
    if (!browse) return;
    for (const region of regions) region.setAttribute("aria-pressed", region.dataset.country === selected);
    browse.href = "search.html" + (selected ? "?" + new URLSearchParams({country:selected}) : "");
    browse.textContent = "Browse all tested paints" + (selected ? " in " + selected : "");
    const panel = panels.find(el => el.dataset.overview === selected);
    for (const el of panels) el.hidden = el !== panel;
    const cohorts = [...panel.querySelectorAll(".cohort")];
    const study = cohorts.find(el => el.dataset.report === report) || cohorts[0];
    const selector = panel.querySelector("select");
    if (selector) selector.value = study.dataset.report;
    for (const el of cohorts) el.hidden = el !== study;
    for (const item of document.querySelectorAll("[data-story]")) {
      item.hidden = study ? (item.dataset.story !== selected || item.dataset.report !== study.dataset.report)
                          : item.dataset.report !== document.querySelector(".finding").dataset.report;
    }
    document.dispatchEvent(new Event("specimen"));
  }
  function selectCountry(report) {
    refresh(report);
    if (!browse || location.protocol === "file:") return;
    const url = new URL(location.href);
    for (const field of [country,input]) {
      if (field.value) url.searchParams.set(field.name, field.value);
      else url.searchParams.delete(field.name);
    }
    if (report) url.searchParams.set("report",report);
    else url.searchParams.delete("report");
    if (url.hash !== "#countries") url.hash = "";
    if (url.href !== location.href) history.pushState(null, "", url);
  }
  function updateFromMap(report) {
    // Changing the sample above the map can add or remove a whole swatch panel.
    // Keep the map in place even when the browser hasn't anchored the scroll.
    const map = document.querySelector(".atlas svg");
    const top = map.getBoundingClientRect().top;
    selectCountry(report);
    const shift = map.getBoundingClientRect().top - top;
    if (Math.abs(shift) > 1) window.scrollBy({top:shift, behavior:"instant"});
  }
  function fromMap(name) {
    country.value = name;
    updateFromMap();
  }
  for (const region of regions) {
    region.addEventListener("click", () => fromMap(region.dataset.country));
    region.addEventListener("keydown", e => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        fromMap(region.dataset.country);
      }
    });
  }
  for (const select of document.querySelectorAll(".study-select")) {
    select.addEventListener("change", () => updateFromMap(select.value));
  }
  for (const choice of document.querySelectorAll(".choices input")) choice.onchange = () => {
    const items = choice.closest("section").querySelectorAll(".feature");
    items.forEach((item, i) => item.hidden = i !== Number(choice.value));
    document.dispatchEvent(new Event("specimen"));
  };

  let index = -1;
  let choices = [];
  function hide() {
    index = -1;
    input.setAttribute("aria-expanded","false");
    input.removeAttribute("aria-activedescendant");
    choices = [];
    list.replaceChildren();
    list.hidden = true;
  }
  function choose(i) {
    const b = choices[i];
    if (!b) return;
    input.value = b.brand || "";
    if (!b.brand) country.value = b.country;
    hide();
    input.focus({preventScroll:true});
    if (!b.brand) selectCountry();
    form.dispatchEvent(new Event("input", {bubbles:true}));
    hide();
  }
  function suggest() {
    hide();
    const q = fold(input.value);
    if (!q) return;
    const scope = country.value;
    const unique = new Map();
    for (const b of brands) {
      const key = fold(b.brand);
      if ((!scope || b.country === scope) && key.includes(q) && !unique.has(key)) unique.set(key,b);
    }
    const matches = [...unique.values()].sort((a,b) =>
      Number(fold(b.brand).startsWith(q)) - Number(fold(a.brand).startsWith(q)));
    choices = countries.filter(c => fold(c).includes(q)).map(country => ({country})).concat(matches).slice(0,5);
    choices.forEach((b,i) => {
      const item = document.createElement("li");
      item.id = "suggestion-" + i;
      item.setAttribute("role","option");
      item.setAttribute("aria-selected","false");
      item.textContent = b.brand || "Country · " + b.country;
      if (b.brand) {
        const label = document.createElement("small");
        label.textContent = [b.country, b.shade, b.date].filter(Boolean).join(" · ");
        item.append(label);
      }
      item.onmousedown = e => e.preventDefault();
      item.onclick = () => choose(i);
      list.append(item);
    });
    list.hidden = !choices.length;
    input.setAttribute("aria-expanded", String(!list.hidden));
  }
  input.addEventListener("focus", suggest);
  input.addEventListener("input", suggest);
  input.addEventListener("click", () => { if (list.hidden) suggest(); });
  input.addEventListener("blur", hide);
  input.addEventListener("keydown", e => {
    if (e.isComposing) return;
    if (e.key === "Escape" && !list.hidden) {
      e.preventDefault();
      hide();
    } else if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      if (list.hidden) suggest();
      if (!choices.length) return;
      e.preventDefault();
      index = e.key === "ArrowDown" ? (index + 1) % choices.length : (index <= 0 ? choices.length : index) - 1;
      [...list.children].forEach((item,i) => item.setAttribute("aria-selected",i === index));
      input.setAttribute("aria-activedescendant",list.children[index].id);
      list.children[index].scrollIntoView({block:"nearest"});
    } else if (e.key === "Enter" && index >= 0) {
      e.preventDefault();
      choose(index);
    }
  });
  country.addEventListener("change", () => selectCountry());
  form.addEventListener("submit", () => {
    const match = exact(input.value);
    if (match) {
      country.value = match;
      input.value = "";
      refresh();
    } else input.value = input.value.trim();
    hide();
  });
  form.addEventListener("formdata", e => {
    for (const key of ["country","brand"]) if (!e.formData.get(key)) e.formData.delete(key);
  });
  if (browse) {
    restoreHome();
    window.addEventListener("popstate", restoreHome);
    window.addEventListener("pageshow", e => { if (e.persisted) restoreHome(); });
  } else {
    form.addEventListener("refresh", () => refresh());
    form.addEventListener("reset", () => setTimeout(refresh, 0));
  }
})();
