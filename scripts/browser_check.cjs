// End-to-end checks for a local docs server or the live GitHub Pages subpath.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const base = process.argv[2] || "http://127.0.0.1:8766/";
const docs = path.resolve(__dirname, "../docs");
const samples = JSON.parse(fs.readFileSync(path.join(docs,"samples.json"),"utf8"));
const byId = new Map(samples.map(s => [s.sample_id, s]));
const countries = [...new Set(samples.map(s=>s.country))].sort();
const expected = name => samples.filter(s=>s.country === name);
const reports = new Set(samples.map(s=>s.report_id));
const visible = "#records [data-id]:not([hidden])";
const tableRow = "tbody tr:not([hidden])";
const screenDir = process.env.LEDGER_SCREENSHOTS;
const sizes = [[1440,900],[1366,768],[768,1024],[390,844],[320,740]];
const errors = [];

function observe(p) {
  p.setDefaultTimeout(12000);
  p.on("pageerror",e => errors.push(e.message));
  p.on("console",m => { if (m.type()==="error") errors.push(m.text()); });
  p.on("response",r => { if (r.url().startsWith(base) && r.status() >= 400) errors.push(r.url()); });
  p.on("requestfailed",r => {
    if (r.url().startsWith(base) && r.failure().errorText !== "net::ERR_ABORTED") errors.push(r.url());
  });
}
async function fits(p) {
  const w = await p.evaluate(()=>[document.documentElement.scrollWidth, innerWidth]);
  assert.ok(w[0] <= w[1]+1, p.url()+" overflows "+w);
}
async function screenshot(p,name,fullPage=false) {
  if (!screenDir) return;
  fs.mkdirSync(screenDir,{recursive:true});
  await p.screenshot({path:path.join(screenDir,name+".png"), fullPage});
}
// These assertions are independent of the generator, including prefixes on brand pages.
const primary = [
  ["Explore","index.html"], ["Search Paints","search.html"], ["Database","database.html"],
  ["Validation","validation.html"], ["Methodology","methods.html"]
];
const research = [
  ["Timelines","comparisons.html#timelines"], ["Brands Across Countries","comparisons.html#cross-country"],
  ["Label Claims vs Results","label-vs-lab.html"], ["Retest Priorities","retest-radar.html"]
];

async function current(p, label) {
  const active = p.locator(".mast nav a[aria-current]");
  await p.waitForFunction(text => document.querySelector(".mast nav a[aria-current]")?.textContent === text, label);
  assert.deepEqual(await active.allTextContents(), [label]);
}

async function headerFits(p) {
  const {links,box,used} = await p.locator(".mast").evaluate(header=>{
    const bounds = el => {
      const {left,top,right,bottom,width,height} = el.getBoundingClientRect();
      return {left,top,right,bottom,width,height};
    };
    return {box:bounds(header), used:innerWidth,
      links:[...header.querySelectorAll("a")].map(a=>({...bounds(a),label:a.textContent.trim()}))};
  });
  assert.equal(links.length,10);
  assert.ok(box.height <= (used >= 768 ? 125 : 206), "Tall header at "+used);
  for(const [i,a] of links.entries()) {
    assert.ok(a.height>=24 && a.width>0 && a.left>=box.left-1 && a.right<=box.right+1 &&
      a.bottom<=box.bottom+1 && a.top>=box.top-1, a.label+" clipped at "+used);
    for(const other of links.slice(i+1)) {
      assert.ok(a.right<=other.left || a.left>=other.right || a.bottom<=other.top || a.top>=other.bottom,
        a.label+" overlaps "+other.label+" at "+used);
    }
  }
}

async function navigation(p) {
  for (const [section,expected] of [["Primary",primary],["Research",research]]) {
    const items = p.getByRole("navigation",{name:section}).getByRole("link");
    assert.deepEqual(await items.evaluateAll(links=>links.map(a=>[a.textContent,a.getAttribute("href")])),expected);
  }
  for (const [label,route] of [...primary,...research]) {
    const link = p.locator(".mast").getByRole("link",{name:label,exact:true});
    await link.click({timeout:45000});
    await p.waitForURL(new URL(route,base).href,{waitUntil:"load", timeout:45000});
    await current(p,label);
    assert.equal(await p.title(),label+" | Lead Paint Ledger");
    if (label !== "Explore") {
      const heading = route.includes("#") ? "#"+route.split("#")[1]+" .section-heading > :first-child" : "h1";
      assert.equal(await p.locator(heading).first().innerText(),label);
    }
    await headerFits(p);
    if (label==="Database") {
      for(const file of ["screening.html","samples.csv","samples.json"]) {
        for(const area of ["main","footer"]) assert.ok(await p.locator(area+' a[href="'+file+'"]').count());
      }
    }
  }
  // Old bookmarks must keep the query. Section changes should use the same document.
  const legacy = new URL("index.html?country=India#cross-country",base);
  await p.goto(legacy.href,{waitUntil:"commit"});
  await p.waitForURL("**/comparisons.html?country=India#cross-country",{waitUntil:"load"});
  await current(p,"Brands Across Countries");
  const stamp = await p.evaluate(()=>performance.timeOrigin);
  await p.locator(".research-nav").getByText("Timelines",{exact:true}).click();
  await current(p,"Timelines");
  assert.equal(new URL(p.url()).search,"?country=India");
  assert.equal(await p.evaluate(()=>performance.timeOrigin),stamp);
  await p.goBack();
  await current(p,"Brands Across Countries");
  assert.equal(await p.title(),"Brands Across Countries | Lead Paint Ledger");
  await p.goForward();
  await current(p,"Timelines");
  for (const [hash, file, label] of [
    ["india","comparisons","Timelines"], ["validation","validation","Validation"], ["methods","methods","Methodology"]
  ]) {
    await p.goto(new URL("index.html?country=India#"+hash,base).href, {waitUntil:"commit"});
    await p.waitForURL("**/"+file+".html?country=India#"+hash, {waitUntil:"load"});
    await current(p,label);
  }
  await p.locator(".wordmark").click();
  await current(p,"Explore");
  console.log("All nine navigation links, heading and title text, legacy bookmarks, same-page hashes and browser history passed.");
}

async function tests(b) {
  const p = await b.newPage({viewport:{width:1440,height:900}, reducedMotion:"reduce", hasTouch:true});
  observe(p);
  const go = async url => {
    const res = await p.goto(new URL(url,base).href, {timeout:60000});
    assert.ok(res.ok(),res.url());
  };
  const one = selector => p.locator(selector);
  const has = async (selector, phrase) => {
    const actual = await one(selector).first().innerText();
    assert.ok(actual.includes(phrase), phrase + " missing from " + actual.slice(0,400));
  };
  const brand = one("#brand");
  const country = one("#country");
  const feature = "[data-story]:not([hidden]) .feature:not([hidden])";
  const region = name => one('svg [data-country="'+name+'"]');
  const resultURL = () => p.waitForURL(url=>url.pathname.endsWith("/search.html"),{waitUntil:"load",timeout:45000});
  async function countryState(name) {
    assert.equal(await country.inputValue(),name);
    assert.equal(await one("#study-example").isVisible(),name==="Philippines");
    assert.equal(await one("#study-guide").isVisible(),name!=="Philippines");
    assert.equal(await one("[data-country][aria-pressed=true]").getAttribute("data-country"),name);
    await has("[data-overview]:not([hidden]) h2",name);
    const n = expected(name).filter(s=>s.lab_duplicate!=="true").length;
    await has("[data-overview]:not([hidden]) a",String(n));
    assert.equal(await one("#browse").getAttribute("href"),"search.html?"+new URLSearchParams({country:name}));
    const s = byId.get(await one(feature).getAttribute("data-id"));
    assert.equal(s.country,name);
    assert.ok(s.brand_status==="named" && s.lab_duplicate==="false" && s.lead_ppm);
    assert.equal(s.limit_in_force_ppm ? s.above_limit : s.above_90,"true");
    assert.equal(await brand.getAttribute("placeholder"),"Try "+s.brand_raw.split(" (")[0]);
    await has(feature,s.colour);
    assert.equal(await one(feature+" .sources a").last().getAttribute("href"),s.source_url);
    if(name==="Indonesia"){
      await has("#overview","Indonesia · 2021");
      await has("#overview","78 of 101 solvent-based paint samples above the 90 ppm benchmark");
      await has("#overview","binding limit was unverified");
      assert.doesNotMatch(await one("#overview").innerText(),/violation|120|88 of/);
    }
    if(name==="Bangladesh") await has("#overview","68 of 161");
  }
  await go("");
  await has("h1","Was your paint tested for lead?");
  await has(".problem","developing brain");
  assert.ok(await one("#study-example").isVisible());
  const finding = await one("#study-example .finding").getAttribute("href");
  await go(await one("#study-example a").first().getAttribute("href"));
  assert.equal(await one(tableRow).count(),5);
  assert.ok((await one(tableRow).allTextContents()).every(t=>t.includes("philippines-2023")));
  await one(".tools input[type=search]").fill("");
  assert.ok(await one(tableRow).count()>5);
  assert.equal(new URL(p.url()).search,"");
  await go(finding);
  await has("#result-count","1 matching sample");
  assert.equal(await one(visible).getAttribute("data-id"),"philippines-2023:PH-36");
  await has(visible,"78,000 ppm");
  await current(p,"Search Paints");
  await go("");
  await navigation(p);
  assert.equal(await country.inputValue(),"");
  await current(p,"Explore");
  assert.equal(countries.length,7);
  assert.deepEqual(await one("#countries a").allTextContents(),countries);
  assert.deepEqual((await one("#country option").allTextContents()).slice(1),countries);
  assert.deepEqual(await one("svg [data-country] text").allTextContents(),countries);
  assert.ok(await region("Indonesia").locator("path").count() >= 10);
  await one(".paint canvas").waitFor();
  for(const [width,height] of sizes){
    await p.setViewportSize({width,height});
    await fits(p);
    assert.equal(await one("nav a:visible").count(),9);
    await headerFits(p);
    const r = await one(".primary").boundingBox();
    assert.ok(r.y+r.height <= height);
    const labels = await one(".atlas text").evaluateAll(texts=>texts.map(t=>{
      const a = t.getBoundingClientRect(), svg = t.ownerSVGElement.getBoundingClientRect();
      return {x:a.x, y:a.y, r:a.right, b:a.bottom, fits:a.left>=svg.left && a.right<=svg.right && a.top>=svg.top && a.bottom<=svg.bottom};
    }));
    for (const [i,a] of labels.entries()){
      assert.ok(a.fits,"Clipped label "+countries[i]+" at "+width);
      for(const c of labels.slice(i+1)) assert.ok(a.r<=c.x || c.r<=a.x || a.b<=c.y || c.b<=a.y,"Overlapping labels at "+width);
    }
    await screenshot(p,"explore-"+width,width<=768);
    if(width===1440) await screenshot(p,"desktop",true);
    if(width===390) await screenshot(p,"mobile",true);
  }
  await region("Indonesia").locator("text").tap();
  await countryState("Indonesia");
  await brand.tap();
  await has("#suggestions","Ftalit");
  await one("#suggestions li").first().tap();
  assert.equal(await brand.inputValue(),"Ftalit");
  await region("Kenya").locator("text").tap();
  assert.equal(await brand.inputValue(),"Ftalit");
  await brand.fill("");
  await p.setViewportSize({width:1366,height:768});
  for (const name of countries) {
    await country.selectOption("");
    await region(name).locator("text").click();
    await countryState(name);
    await country.selectOption("");
    await one("#countries a").filter({hasText:name}).click();
    await countryState(name);
    await country.selectOption("");
    await country.selectOption(name);
    await countryState(name);
    await brand.fill("  "+name.toUpperCase()+"  ");
    await has("#suggestions","Country · "+name);
    await one("#suggestions li").first().click();
    assert.equal(await brand.inputValue(),"");
    await countryState(name);
    await fits(p);
  }
  await region("Kenya").press("Enter");
  await countryState("Kenya");
  await region("Indonesia").press("Space");
  await countryState("Indonesia");
  await region("Kenya").press("Space");
  await region("Indonesia").locator("circle").click();
  await countryState("Indonesia");
  await screenshot(p,"indonesia",true);
  await one("#browse").click();
  await resultURL();
  assert.equal(new URL(p.url()).search,"?country=Indonesia");
  await has("#result-count","101 matching samples");
  const ids = new Set();
  let above = 0;
  for (;;) {
    for(const row of await one(visible).evaluateAll(rows=>rows.map(node=>[node.dataset.id,node.innerText]))){
      const s=byId.get(row[0]);
      assert.ok(s && s.country==="Indonesia" && !ids.has(row[0]) && s.lab_duplicate==="false");
      ids.add(row[0]);
      const high = row[1].includes("Above 90 ppm benchmark");
      assert.equal(high,s.above_90==="true",row[0]);
      above+=Number(high);
    }
    if (await one("#next").isDisabled()) break;
    await one("#next").click();
  }
  assert.equal(ids.size,101);
  assert.equal(above,78);
  await p.reload();
  await has("#result-count","101–101");
  await p.goBack();
  await has("#result-count","51–100");
  await p.goBack();
  await has("#result-count","1–50");
  console.log("Map, list, country menu, touch, suggestions and keyboard passed. 101 distinct Indonesia samples, 78 above 90.");
  await go("?country=Philippines");
  await has(feature,"PH-36");
  await has(feature,"78,000 ppm");
  await has(feature,"7 May 2022");
  await has(feature,"Lead Free");
  await has(feature,"Report PDF p. 30");
  const yellow = await one(feature+" .aerosol").evaluate(el=>getComputedStyle(el).getPropertyValue("--shade"));
  await one("[data-story=Philippines] input:checked").press("ArrowRight");
  await has(feature,"PH-35");
  await has(feature,"13,000 ppm");
  await has(feature,"7 Sep 2021");
  await one(feature+" canvas").waitFor();
  assert.equal(await one(".paint canvas").count(),1);
  assert.notEqual(yellow,await one(feature+" .aerosol").evaluate(el=>getComputedStyle(el).getPropertyValue("--shade")));
  await screenshot(p,"green",true);
  await one("[data-story=Philippines] input:checked").press("ArrowLeft");
  await one(feature+" .sources a").first().click();
  await resultURL();
  await has(visible,"philippines-2023:PH-36");
  await has(visible,"SGS Forensic Laboratories");
  assert.equal(await one(visible+" .summary a").getAttribute("href"),byId.get("philippines-2023:PH-36").source_url);
  await screenshot(p,"evidence",true);
  await go("");
  await country.selectOption("India");
  await brand.fill(" InDonESia ");
  await has("#suggestions","Country · Indonesia");
  await brand.press("Enter");
  await resultURL();
  assert.equal(new URL(p.url()).search,"?country=Indonesia");
  await has("#result-count","101 matching samples");
  assert.equal(await brand.inputValue(),"");
  await go("search.html?brand=Indonesia");
  await has("#retry","Country match · Indonesia");
  await one(".primary").click();
  await has("#result-count","101 matching samples");
  await brand.focus();
  await brand.press("ArrowDown");
  await brand.press("Enter");
  assert.equal(await brand.inputValue(),"Ftalit");
  await has("#result-count","2 matching samples");
  await has(visible,"150,000 ppm");
  await p.reload();
  await has("#result-count","2 matching samples");
  await go("");
  await country.selectOption("India");
  await brand.fill("Spark");
  await one(".primary").click();
  await resultURL();
  assert.equal(await country.inputValue(),"India");
  assert.equal(await brand.inputValue(),"Spark");
  assert.equal(await one(visible).count(),3);
  await has(visible, "Tested 2023");
  const summary = one(visible+" summary").first();
  await summary.scrollIntoViewIfNeeded();
  const snapshot = [p.url(),await p.evaluate(()=>scrollY)];
  await summary.click();
  await has(visible,"118,417");
  await has(visible,"53,000");
  assert.equal(await one(visible+' a[href$="#page=24"]').first().isVisible(),true);
  await summary.click();
  assert.deepEqual([p.url(),await p.evaluate(()=>scrollY)],snapshot);
  assert.equal(await summary.evaluate(e=>document.activeElement === e),true);
  await summary.click();
  await one(visible+' a[href^="brands/"]').first().click();
  await p.waitForURL("**/brands/*.html",{waitUntil:"load"});
  await current(p,"Database");
  assert.equal(await one(".mast nav a[aria-current]").getAttribute("aria-current"),"location");
  for (const [name,target] of [...primary,...research]) {
    const link = one(".mast nav").getByRole("link",{name,exact:true});
    assert.equal(await link.getAttribute("href"),"../"+target);
  }
  await p.goBack();
  await has(visible,"118,417");
  assert.equal(await brand.inputValue(),"Spark");
  await one("#research summary").click();
  await one("#colour").fill("yellow");
  await one("#kind").selectOption("solvent-based home use");
  assert.match(await one(visible).first().getAttribute("data-id"),/IND-434/);
  await brand.fill("unknownXYZ123");
  await has("#result-count","No matching test found.");
  await has("#empty","another spelling");
  await one(".clear").click();
  await p.waitForFunction(()=>!document.getElementById("pager").hidden);
  await brand.fill("");
  await one(".primary").click();
  assert.equal(new URL(p.url()).search,"");
  const reached = new Set();
  for (;;) {
    const pageRows = await one(visible).evaluateAll(rows=>rows.map(row=>({
      id:row.dataset.id, text:row.textContent, links:Array.from(row.querySelectorAll("a"),a=>a.href)
    })));
    for (const row of pageRows) {
      const s = byId.get(row.id);
      assert.ok(s && !reached.has(row.id),row.id);
      for (const url of [s.source_url,s.label_source_url,s.law_source_url].filter(Boolean)) {
        assert.ok(row.links.includes(url),row.id+" "+url);
      }
      assert.ok(row.text.includes(s.country) && row.text.includes(s.study_year),row.id);
      assert.ok(row.text.includes(s.claim_verdict),row.id);
      reached.add(row.id);
    }
    if (await one("#next").isDisabled()) break;
    await one("#next").click();
  }
  assert.equal(reached.size, samples.length);
  console.log(reached.size,"rows reached through pagination. Evidence destinations match exports.");
  if(!await one("#sample").isVisible()) await one("#research summary").click();
  for (const [id,phrase] of [
    ["bangladesh-2021:BGD-328","Anonymized in source report (Brand 7)"],
    ["india-2019:TL-10","Brand undisclosed"],["indonesia-2021:IDA_212","< 70 ppm"],
    ["indonesia-2021:IDA_131","150,000 ppm"],["indonesia-2021:IDA_132","At or below 90 ppm benchmark"],
    ["philippines-2023:PH-06","Unresolved relative to 90 ppm"],
    ["india-2020:TL-22","Exceeds stated limit"],["india-2019:TL-19","lab duplicate"]
  ]) {
    await one("#sample").fill(id);
    const item = one(visible).first();
    assert.ok(await item.count(), id+" missing · "+p.url()+" · "+await one("#result-count").innerText());
    assert.equal(await item.getAttribute("data-id"),id);
    await item.locator("summary").click();
    assert.equal(await country.inputValue(),"","Opening a result must preserve the country filter");
    await has(visible,phrase);
    if (id.includes("BGD-")) {
      await one("#named").check();
      await has("#result-count","No matching test found.");
      await one("#named").uncheck();
    }
  }
  await one("#sample").fill("");
  await one("#manufacturer").fill("Kansai");
  await country.selectOption("Indonesia");
  if(!await one(visible+" details").first().evaluate(el=>el.open)) await one(visible+" summary").first().click();
  await has(visible,"Kansai");
  await one(visible+' a[href^="brands/"]').first().click();
  await p.waitForURL("**/brands/*.html",{waitUntil:"load"});
  await has("main","Indonesia");
  await go("search.html?country=Bangladesh&year=2025");
  await has("#result-count","68 matching samples");
  await has("#coverage","161 tested");
  for (const suffix of ["csv","json"]) {
    const file = "samples."+suffix;
    const [dl] = await Promise.all([p.waitForEvent("download"),one('a[download][href="'+file+'"]').click()]);
    const normalize = data=>data.toString("utf8").replaceAll("\r\n","\n");
    assert.ok(normalize(fs.readFileSync(await dl.path())) === normalize(fs.readFileSync(path.join(docs,file))),file);
  }
  await go("database.html");
  assert.equal(await one("#records tbody tr").count(),samples.length);
  for(const name of countries){
    await country.selectOption(name);
    const count = expected(name).filter(s=>s.lab_duplicate==="false").length;
    await has("#result-count",count+" matching samples");
    if(name === "Bangladesh"){
      await one("#named").check();
      assert.ok(await one("#records tr[data-named=anonymized][hidden]").count() > 0);
      assert.equal(await one(visible+"[data-named=anonymized]").count(),0);
      await one("#named").uncheck();
    }
  }
  await country.selectOption("");
  await brand.fill("Indonesia");
  await has("#result-count","No matching test found.");
  await one(".clear").click();
  await one("#pager").waitFor();
  await screenshot(p,"database");
  await go("validation.html");
  await one("#validation .tools button").filter({hasText:"Differs"}).click();
  assert.ok(await one("#validation tbody tr:visible").count() > 0);
  await one("#validation .tools button").filter({hasText:"All Reports"}).click();
  assert.equal(await one("#validation tbody tr:visible").count(),reports.size);
  await one("#validation .tools input").fill("Indonesia");
  assert.equal(await one("#validation tbody tr:visible").count(),1);
  await one("#validation .tools input").fill("");
  await screenshot(p,"validation");
  await go("index.html#timelines");
  await p.waitForURL("**/comparisons.html#timelines",{waitUntil:"load"});
  assert.equal(await one("#timelines article").count(),5);
  assert.equal(await one("#timelines .country").count(),countries.length);
  await one("#timelines .context summary").first().click();
  assert.ok((await one("#timelines .context a").first().getAttribute("href")).includes("#page="));
  await has("#indonesia","No binding limit verified");
  await go("retest-radar.html");
  await has("main","PH-24");
  await one(".tools input").fill("Spark");
  await has(tableRow,"118,417");
  await go("label-vs-lab.html");
  await one(".tools input[type=search]").fill("TL-22");
  await has(tableRow,"240 ppm");
  await go("screening.html");
  await one(".tools input").fill("09Pam065");
  await has(tableRow,"Coat Saver");
  await p.setViewportSize({width:390,height:844});
  await go("");
  await one("#browse").click();
  await resultURL();
  await brand.fill("Kangaroo");
  await country.selectOption("Bangladesh");
  await has(visible,"190,000 ppm");
  await fits(p);
  await one(visible+" summary").first().click();
  await fits(p);
  await screenshot(p,"phone-result");
  for(const page of ["database","validation","methods","comparisons","label-vs-lab","screening","retest-radar"]){
    await go(page+".html");
    await current(p, ({validation:"Validation",methods:"Methodology",comparisons:"Timelines",
      "label-vs-lab":"Label Claims vs Results","retest-radar":"Retest Priorities"})[page] || "Database");
    for(const width of [390,320,768]){
      await p.setViewportSize({width,height:844});
      await fits(p);
      await headerFits(p);
    }
  }
  const plain = await b.newPage({javaScriptEnabled:false});
  observe(plain);
  await plain.goto(new URL("search.html",base).href);
  assert.equal(await plain.locator(visible).count(),samples.length);
  assert.equal(await plain.locator(".mast nav a:visible").count(),9);
  await plain.close();
  assert.deepEqual(errors,[]);
  console.log("Evidence, forms, history, tables, downloads, no-script fallback and responsive navigation passed. No page errors.");
}

(async()=>{
  const channel = process.env.BROWSER_CHANNEL || (process.platform === "win32" ? "msedge" : undefined);
  const browser = await chromium.launch({channel,headless:true});
  try { await tests(browser); } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exitCode=1});
