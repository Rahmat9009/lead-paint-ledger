// Optional end-to-end checks. Start the local docs server before running this file.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const base = process.argv[2] || "http://127.0.0.1:8765/";
const docs = path.resolve(__dirname, "../docs");
const samples = JSON.parse(fs.readFileSync(path.join(docs,"samples.json"),"utf8"));
const byId = new Map(samples.map(s => [s.sample_id, s]));

async function checks(b) {
  const p = await b.newPage({viewport:{width:1330,height:860},reducedMotion:"reduce"});
  p.setDefaultTimeout(7000);
  const errors = [];
  p.on("pageerror",e => errors.push(e.message));
  p.on("response",r => { if (r.url().startsWith(base) && r.status() >= 400) errors.push(r.url()); });
  const go = url => p.goto(new URL(url,base).href);
  const one = selector => p.locator(selector);
  const has = async (selector, phrase) => {
    const actual = await one(selector).first().innerText();
    assert.ok(actual.includes(phrase), phrase + " missing from " + actual.slice(0,300));
  };
  await go("");
  await one("#countries button").first().waitFor();
  const countries = [...new Set(samples.map(s=>s.country))].sort();
  assert.equal(await one("#countries button").count(),7);
  for (const country of countries) {
    await one("#countries button").filter({hasText:country}).click();
    await has("#ledger h2",country);
    assert.equal(await one("#ledger p[data-named]").count(),samples.filter(s=>s.country===country).length);
    if (country === "Indonesia") await has("#ledger","78/101");
    if (country === "Bangladesh") {
      await has("#ledger","68 of 161");
      await one("#ledger input").check();
      assert.ok(await one("#ledger p[data-named=anonymized][hidden]").count() > 0);
    }
    await p.keyboard.press("Escape");
  }
  await one("#validation .tools button").filter({hasText:"Differs"}).click();
  assert.ok(await one("#validation tbody tr:visible").count() > 0);
  await one("#validation .tools button").filter({hasText:"All Reports"}).click();
  assert.equal(await one("#validation tbody tr:visible").count(),23);
  assert.equal(await one("#timelines article").count(),5);
  await one("#timelines .context summary").first().click();
  assert.ok((await one("#timelines .context a").first().getAttribute("href")).includes("#page="));
  await one(".hero select").selectOption("India");
  await one(".hero input").fill("Spark");
  await one(".hero button").click();
  await p.waitForURL(url => url.pathname.endsWith("/search.html") && url.searchParams.get("brand") === "Spark",
                     {waitUntil:"load"});
  assert.equal(await one("#country").inputValue(),"India");
  assert.equal(await one("#brand").inputValue(),"Spark");
  const visible = "tbody tr:not([hidden])";
  await has(visible, "Tested 2023");
  await one("#latest summary").click();
  await has("#latest","118,417");
  await has("#latest","53,000");
  assert.ok((await one("#latest a").last().getAttribute("href")).endsWith("#page=24"));
  await one("#colour").fill("yellow");
  await one("#kind").selectOption("solvent-based home use");
  await has(visible, "IND-434");
  await one("#brand").fill("unknownXYZ123");
  await has("#result-count","No matching test found.");
  await one("#filters button").click();
  await p.waitForFunction(()=>!document.getElementById("pager").hidden);
  const reached = new Set();
  for (;;) {
    const pageRows = await one(visible).evaluateAll(rows=>rows.map(row=>({
      id:row.dataset.id, text:row.innerText, links:Array.from(row.querySelectorAll("a"),a=>a.href)
    })));
    for (const row of pageRows) {
      const s = byId.get(row.id);
      assert.ok(s && !reached.has(row.id),row.id);
      assert.ok(row.links.includes(s.source_url),row.id);
      if(s.label_source_url) assert.ok(row.links.includes(s.label_source_url),row.id);
      if(s.law_source_url) assert.ok(row.links.includes(s.law_source_url),row.id);
      assert.ok(row.text.includes(s.country) && row.text.includes(s.study_year),row.id);
      assert.ok(row.text.includes(s.claim_verdict),row.id);
      reached.add(row.id);
    }
    if (await one("#next").isDisabled()) break;
    await one("#next").click();
  }
  assert.equal(reached.size, samples.length);
  console.log(reached.size,"rows reached through pagination. All evidence destinations match exports.");
  await one("#research summary").click();
  for (const [id,phrase] of [
    ["bangladesh-2021:BGD-328","Anonymized in source report (Brand 7)"],
    ["india-2019:TL-10","Brand undisclosed"],["indonesia-2021:IDA_212","< 70 ppm"],
    ["indonesia-2021:IDA_132","At or below 90 ppm benchmark"],
    ["philippines-2023:PH-06","Unresolved relative to 90 ppm"],
    ["india-2020:TL-22","Exceeds stated limit"],["india-2019:TL-19","lab duplicate"]
  ]) {
    await one("#sample").fill(id);
    await has(visible,phrase);
    if (id.includes("BGD-")) {
      await one("#named").check();
      await has("#result-count","No matching test found.");
      await one("#named").uncheck();
    }
  }
  await one("#sample").fill("");
  await one("#manufacturer").fill("Kansai");
  await one("#country").selectOption("Indonesia");
  await has(visible,"Kansai");
  await one(visible+" td:first-child a").first().click();
  await p.waitForURL("**/brands/*.html",{waitUntil:"load"});
  await has("main","Indonesia");
  await go("search.html?country=Bangladesh&year=2025");
  await has("#result-count","68 matching samples");
  await has(visible,"161 tested");
  for (const suffix of ["csv","json"]) {
    const file = "samples."+suffix;
    const [dl] = await Promise.all([p.waitForEvent("download"),one('a[download][href="'+file+'"]').click()]);
    assert.deepEqual(fs.readFileSync(await dl.path()), fs.readFileSync(path.join(docs,file)));
  }
  await go("retest-radar.html");
  await has("main","PH-24");
  await one(".tools input").fill("Spark");
  await has(visible,"118,417");
  await go("label-vs-lab.html");
  await one(".tools input[type=search]").fill("TL-22");
  await has(visible,"240 ppm");
  await go("screening.html");
  await one(".tools input").fill("09Pam065");
  await has(visible,"Coat Saver");
  await p.setViewportSize({width:390,height:844});
  await go("");
  await one(".menu").click();
  await one("nav a[href='search.html']").click();
  await p.waitForURL("**/search.html",{waitUntil:"load"});
  await one("#brand").fill("Kangaroo");
  await one("#country").selectOption("Bangladesh");
  await has(visible,"190,000 ppm");
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth <= innerWidth+1));
  assert.deepEqual(errors,[]);
  console.log("Seven country dialogs, timelines, filters, product histories, labels, XRF, downloads and phone navigation passed.");
}

(async()=>{
  const channel = process.env.BROWSER_CHANNEL || (process.platform === "win32" ? "msedge" : undefined);
  const browser = await chromium.launch({channel,headless:true});
  try { await checks(browser); } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exitCode=1});
