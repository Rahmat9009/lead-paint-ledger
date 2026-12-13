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
  const nav = $("nav");
  const menu = el("button", "Menu", $(".mast-inner"), "menu");
  nav.before(menu);
  function toggle(open) {
    nav.classList.toggle("visible", open);
    menu.setAttribute("aria-expanded", open);
  }
  toggle(false);
  menu.onclick = () => toggle(!nav.classList.contains("visible"));
  nav.onclick = () => toggle(false);
  document.addEventListener("keydown", e => {
    if (e.key === "Escape" && nav.classList.contains("visible")) {
      toggle(false);
      menu.focus();
    }
  });

  function controls(parent) {
    const bar = document.createElement("div");
    bar.className = "tools";
    parent.before(bar);
    return bar;
  }
  function filterText(parent, items, label) {
    const bar = controls(parent);
    const input = el("input", "", el("label", label, bar));
    input.type = "search";
    const output = el("output", "", bar);
    const index = items.map(item => item.textContent.toLowerCase());
    const groups = [...new Set(items.map(item => item.closest(".scroll-table")).filter(Boolean))];
    input.oninput = () => {
      let count = 0;
      items.forEach((item,i) => {
        item.hidden = !index[i].includes(input.value.trim().toLowerCase());
        if (!item.hidden) count++;
      });
      groups.forEach(group => {
        group.hidden = !group.querySelector("tbody tr:not([hidden])");
        const details = group.closest("details.match");
        if (details) details.hidden = group.hidden;
      });
      output.textContent = count ? count + " results" : "No results. Try another name or country.";
    };
  }
  if (!$("#explore")) {
    if (/label-vs-lab|retest-radar/.test(location.pathname)) {
      filterText($(".scroll-table"), all("tbody tr"), "Filter records");
    }
    return;
  }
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
  const rows = all("tbody tr",audit);
  for (const pill of all(".status",audit)) {
    const value = pill.textContent;
    if (value.startsWith("matches")) pill.classList.add("ok");
    else if (!value.startsWith("not in")) {
      pill.classList.add("diff");
      if (!value.startsWith("differs")) pill.textContent = "Differs · " + value;
    }
  }
  const filters = controls(audit);
  ["All Reports","Matches","Differs","In Oct 2024 IPEN DB"].forEach((label,i) => {
    const btn = el("button", label, filters);
    btn.setAttribute("aria-pressed", i === 0);
    btn.onclick = () => {
      all("button",filters).forEach(b => b.setAttribute("aria-pressed",b===btn));
      rows.forEach(row => {
        const [report,ipen] = all(".status",row);
        row.hidden = ![true,report.matches(".ok"),report.matches(".diff"),!ipen.textContent.startsWith("not in")][i];
      });
      result.textContent = rows.filter(r=>!r.hidden).length + " reports";
      audit.scrollTop = 0;
    };
  });
  const result = el("output",rows.length + " reports",filters);
  const dialog = $("dialog"), tip = $("#tip"), ledger = $("#ledger");
  $("button",dialog).onclick = () => dialog.close();
  const hide = () => tip.hidden = true;
  document.addEventListener("keydown", e => { if (e.key === "Escape") hide(); });
  window.addEventListener("scroll", () => {
    if (!document.querySelector("[data-country]:hover, #countries button:hover")) hide();
  });
  const load = async url => (await fetch(url)).json();
  Promise.all([load("laws.json"),load("samples.json")]).then(([laws,samples]) => {
    for (const [name,rules] of Object.entries(laws)) {
      const data = samples.filter(s => s.country === name);
      const physical = data.filter(s => s.lab_duplicate !== "true");
      const rule = rules.find(r => r.scope === "solvent-based home use");
      const standard = rule.limit_ppm + " ppm · Effective " + rule.date;
      const pre = physical.filter(s => s.law_status === "before" && s.paint_type === rule.scope);
      const post = physical.filter(s => s.limit_in_force_ppm);
      const year = Math.max(...post.map(s => +s.study_year));
      function rate(list, before=false) {
        if (!list.length) return "No eligible samples";
        const n = list.filter(s => before ? +s.lead_ppm > +rule.limit_ppm : s.above_limit === "true").length;
        return n + "/" + list.length + " · " + Math.round(100*n/list.length) + "%";
      }
      const latest = post.length ? year + " · " + rate(post.filter(s => +s.study_year===year)) + " above applicable limits" : "No post-law study";
      function open() {
        hide();
        ledger.replaceChildren();
        el("h2", name, ledger).id = "place";
        el("small",standard,ledger);
        el("p","Solvent-based household paint. Other categories may have different dates or limits.",ledger);
        const context = el("details","",ledger);
        el("summary","Legal sources by paint type",context);
        for (const r of rules) {
          const a = el("a",r.scope + " · " + r.limit_ppm + " ppm · " + r.date,el("p","",context));
          a.href = r.source_url + "#page=" + r.source_page.split("-")[0];
        }
        const note = document.getElementById(name.toLowerCase().replace(" ","-"))?.querySelector(".context .sub");
        if (note) context.append(note.cloneNode(true));
        const kpis = el("div","",ledger,"kpis");
        for (const [label,value] of [["Before · above later household limit",rate(pre,true)],["After · above binding limits, all types",rate(post)]]) {
          const card = el("div",label,kpis);
          el("strong",value,card);
          const before = label.startsWith("Before");
          const list = before ? pre : post;
          if (list.length) {
            const counts = {true:0, false:0, censored_below:0, unknown:0};
            for (const sample of list) {
              let key = sample.above_limit;
              if (before) {
                key = sample.above_90;
                if (+rule.limit_ppm !== 90) {
                  key = sample.lead_ppm ? String(+sample.lead_ppm > +rule.limit_ppm)
                    : sample.censor_limit_ppm && +sample.censor_limit_ppm <= +rule.limit_ppm ? "censored_below" : "unknown";
                }
              }
              counts[key]++;
            }
            el("span",counts.true+" measured above ? "+counts.false+" at or below ? "+
              counts.censored_below+" censored below ? "+counts.unknown+" unresolved",card,"sub");
          }
        }
        el("p","All studies pooled within each scope. Unresolved results stay in the denominator. Lab duplicates excluded.",ledger,"sub");
        for (const id of [...new Set(data.sort((a,b)=>a.study_year-b.study_year).map(s=>s.report_id))]) {
          const group = data.filter(s=>s.report_id===id);
          const details = el("details","",ledger,"match");
          el("summary",group[0].study_year + " · " + id + " · " + group.length + " records",details);
          for (const s of group) {
            const row = el("p","",details);
            el("strong",s.brand_raw || "Brand undisclosed",row);
            el("span",[s.colour,s.paint_type,s.purchase_period,s.ngo,s.lab,s.lab_duplicate==="true"?"Lab duplicate":""].filter(Boolean).join(" · "),row,"sub");
            const status = {true:"Measured above",false:"At or below",unknown:"Unresolved at",censored_below:"Censored below"};
            const label = s.limit_in_force_ppm ? status[s.above_limit]+" "+s.limit_in_force_ppm+" ppm" : s.law_status==="before"?"Pre-law":s.law_status;
            row.append((s.lead_ppm_raw ? s.lead_ppm_raw+" ppm" : "Unreported")+" · "+label+" · ");
            el("a","PDF p. "+s.source_page,row).href=s.source_url;
          }
        }
        dialog.showModal();
        dialog.scrollTop = 0;
        dialog.onclose = hide;
      }
      const button = el("button",name,$("#countries"));
      el("span","↗",button).setAttribute("aria-hidden","true");
      const region = $('[data-country="'+name+'"]');
      for (const target of [button,region]) {
        target.setAttribute("aria-haspopup","dialog");
        target.setAttribute("aria-label",name+". Household "+standard+". "+latest);
        target.onclick = open;
        if (target===region) target.onkeydown = e => {
          if (["Enter"," "].includes(e.key)) { e.preventDefault(); open(); }
        };
        target.onmousemove = target.onmouseenter = target.onfocus = () => {
          tip.textContent = [name,"Household · "+standard,latest,"Click for full country ledger"].join("\n");
          tip.hidden=false;
          const rect=target.getBoundingClientRect();
          tip.style.left=Math.max(8,Math.min(innerWidth-tip.offsetWidth-12,rect.left))+"px";
          tip.style.top=(rect.top>tip.offsetHeight+10?rect.top-tip.offsetHeight-6:rect.bottom+6)+"px";
          region.classList.add("active");
        };
        target.onmouseleave = target.onblur = () => { hide(); region.classList.remove("active"); };
      }
    }
  }).catch(error => {
    console.error(error);
    el("a","Explore all samples in Search",$("#countries")).href="search.html";
  });
})();
