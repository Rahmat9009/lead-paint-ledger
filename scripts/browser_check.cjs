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
  ["Database","database.html"], ["Search Paints","search.html"],
  ["Validation","validation.html"], ["Label Checks","label-vs-lab.html"]
];
const cross = "Brands found in multiple countries";
const retest = "Which brands should be tested again?";
const news = JSON.parse(fs.readFileSync(path.join(docs,"../pipeline/headlines.json"),"utf8"));

async function current(p, label) {
  await p.waitForFunction(text => {
    const active = document.querySelector("[aria-current]");
    if (!active) return false;
    return (active.getAttribute("aria-label") || active.textContent) === text;
  },label);
  assert.equal(await p.locator("[aria-current]").count(),1);
}

async function headerFits(p) {
  const {links,box,used} = await p.locator(".mast").evaluate(header=>{
    const bounds = el => {
      const {left,top,right,bottom,width,height} = el.getBoundingClientRect();
      return {left,top,right,bottom,width,height};
    };
    return {box:bounds(header), used:innerWidth,
      links:[...header.querySelectorAll("a.wordmark, nav>a, summary")].map(a=>({...bounds(a),label:a.textContent.trim()}))};
  });
  assert.equal(links.length,6);
  assert.ok(links.every(a=>Math.abs((a.top+a.bottom-box.top-box.bottom)/2)<2));
  assert.ok(box.height <= 80, "Tall header at "+used);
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
  const items = p.getByRole("navigation").getByRole("link");
  assert.deepEqual(await items.evaluateAll(links=>links.map(a=>[a.innerText,a.getAttribute("href")])),primary);
  for (const [label,route] of primary) {
    const link = p.locator(".mast").getByRole("link",{name:label,exact:true});
    await link.click({timeout:45000});
    await p.waitForURL(new URL(route,base).href,{waitUntil:"load", timeout:45000});
    await current(p,label);
    const title = label==="Label Checks" ? "Label Claims vs Results" : label;
    assert.equal(await p.title(),title+" | Lead Paint Ledger");
    assert.equal(await p.locator("h1").innerText(),title);
    await headerFits(p);
    if (label==="Database") {
      for(const file of ["screening.html","samples.csv","samples.json","methods.html","search.html","retest-radar.html"]) {
        for(const area of ["main","footer"]) assert.ok(await p.locator(area+' a[href="'+file+'"]').count());
      }
      assert.equal(await p.locator("main").getByText(cross,{exact:true}).getAttribute("href"),"comparisons.html#cross-country");
    }
  }
  const more = p.locator(".more summary");
  await more.click();
  assert.deepEqual(await p.locator(".more-links a").allInnerTexts(),["Timelines","Methodology",cross,retest,"XRF screening"]);
  await p.keyboard.press("Escape");
  assert.equal(await p.locator(".more-links").isVisible(),false);
  assert.ok(await more.evaluate(e=>document.activeElement===e));
  await p.keyboard.press("Enter");
  await p.locator(".more-links a").first().click();
  await current(p,"Timelines");
  await p.locator(".cross-link a").click();
  await current(p,cross);
  assert.equal(await p.locator("#cross-title").innerText(),cross);
  // Old bookmarks must keep the query. Section changes should use the same document.
  const legacy = new URL("index.html?country=India#cross-country",base);
  await p.goto(legacy.href,{waitUntil:"commit"});
  await p.waitForURL("**/comparisons.html?country=India#cross-country",{waitUntil:"load"});
  await current(p,cross);
  const stamp = await p.evaluate(()=>performance.timeOrigin);
  await more.click();
  await p.locator(".mast nav").getByText("Timelines",{exact:true}).click();
  assert.equal(await p.locator(".more-links").isVisible(),false);
  await current(p,"Timelines");
  assert.equal(new URL(p.url()).search,"?country=India");
  assert.equal(await p.evaluate(()=>performance.timeOrigin),stamp);
  await p.goBack();
  await current(p,cross);
  assert.equal(await p.title(),cross+" | Lead Paint Ledger");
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
  await current(p,"Lead Paint Ledger home");
  console.log("One-line navigation, heading and title text, legacy bookmarks, same-page hashes and browser history passed.");
}

async function carousel(b) {
  const p = await b.newPage({viewport:{width:390,height:844},hasTouch:true});
  observe(p);
  await p.clock.install();
  await p.goto(base);
  const one = selector=>p.locator(selector);
  const position = async n=>assert.equal(await one("#position").textContent(),n+" / 4");
  await p.waitForTimeout(280);
  assert.equal(await one("#study-position").textContent(),"1 / 7");
  await p.clock.fastForward(10000);
  assert.equal(await one("#study-position").textContent(),"2 / 7");
  assert.equal(await one("#country").inputValue(),"");
  assert.equal(await one("[data-story]:visible").getAttribute("data-report"),"philippines-2023");
  assert.equal(await one("[data-carousel] .play").count(),0);
  await one(".finding:not([inert]) summary").tap();
  await one("#brand").focus();
  await p.waitForTimeout(100);
  assert.equal(await one(".finding details[open]").count(),1);
  await p.clock.fastForward(10000);
  assert.equal(await one("#study-position").textContent(),"2 / 7");
  await one(".finding:not([inert]) summary").click();
  await p.mouse.move(1,1);
  await p.waitForTimeout(100);
  await p.clock.fastForward(10000);
  assert.equal(await one("#study-position").textContent(),"3 / 7");
  await one("#next-study").press("ArrowLeft");
  assert.equal(await one("#study-position").textContent(),"2 / 7");
  await position(1);
  await one(".slides").evaluate(e=>e.scrollIntoView({block:"center"}));
  await p.waitForTimeout(300);
  await p.clock.fastForward(8000);
  await position(1);
  await p.clock.fastForward(1000);
  await position(2);
  await one(".slides").hover();
  await p.clock.fastForward(10000);
  await position(2);
  await p.mouse.move(1,1);
  await p.clock.fastForward(9200);
  await position(3);
  await one(".slide:not([inert]) .follow a").focus();
  await p.keyboard.press("Tab");
  await p.keyboard.press("Tab");
  assert.ok(await one("#next-story").evaluate(e=>document.activeElement===e));
  await p.clock.fastForward(10000);
  await position(3);
  await p.keyboard.press("Enter");
  await position(4);
  assert.ok(await one("#next-story").evaluate(e=>document.activeElement===e));
  await p.clock.fastForward(15000);
  await position(4);
  await one("#prev-story").tap();
  await position(3);
  const cdp = await p.context().newCDPSession(p);
  const {x,y,width} = await one(".slides").boundingBox();
  for(const [type,offset] of [["touchStart",.83],["touchMove",.42],["touchEnd",0]]) {
    await cdp.send("Input.dispatchTouchEvent",{type,touchPoints:offset ? [{x:x+width*offset,y:y+20}] : []});
  }
  await position(4);
  await p.close();
  console.log("Carousel visibility, 9-second autoplay, open notes, hover, resume, keyboard focus and touch swipe passed.");
}

async function newsLinks(p,go) {
  const one = selector=>p.locator(selector);
  assert.equal(news.length,4);
  await go("#headlines");
  assert.equal(await one("#headlines .carousel-controls button").count(),2);
  assert.ok((await one("#headlines .guide").innerText()).includes(reports.size+" reports"));
  const height = await one(".slides").evaluate(e=>e.offsetHeight);
  const track = await one(".slides").boundingBox();
  const controls = await one(".news-controls").boundingBox();
  assert.ok(controls.y>=track.y+track.height && Math.abs(controls.x+controls.width/2-track.x-track.width/2)<1);
  for (const [i,item] of news.entries()) {
    const slide = one(".slide:not([inert])");
    assert.equal(await slide.getAttribute("data-report"),item.report_id);
    assert.equal(await slide.locator("h3").innerText(),item.title);
    assert.equal(await slide.locator(".clipping a").innerText(),"Read original");
    assert.deepEqual(await slide.locator(".clipping a").evaluateAll(links=>links.map(a=>a.href)),[item.url]);
    assert.equal(await slide.locator(".follow a").getAttribute("href"),item.ledger);
    assert.equal(await one(".slide[inert][aria-hidden=true]").count(),3);
    assert.equal(await one(".slides").evaluate(e=>e.offsetHeight),height);
    assert.equal(await one(".slides").evaluate(e=>e.getAnimations({subtree:true}).length),0);
    await screenshot(p,"story-"+(i+1));
    await one("#next-story").click();
  }
  assert.equal(await one("#position").innerText(),"1 / 4");
  for (const [i,item] of news.entries()) {
    if (i) await go("#headlines");
    for (let step=0;step<i;step++) await one("#next-story").click();
    await one(".slide:not([inert]) .follow a").click();
    await p.waitForURL(new URL(item.ledger,base).href,{waitUntil:"load",timeout:45000});
    if (i===0) assert.ok(await one("#india").isVisible());
    if (i===2) {
      assert.equal(await one(tableRow).count(),5);
      assert.ok((await one(tableRow).allTextContents()).every(t=>t.includes("philippines-2023")));
    }
    if (i===1 || i===3) assert.match(await one("#result-count").innerText(),i===1 ? /^101 / : /^68 /);
  }
  console.log("Four news sources, Ledger actions, accessible slide state and reduced motion passed.");
}

async function featuredStudies(p) {
  const section = p.locator("#studies");
  const seen = new Set();
  const active = section.locator(".finding:not([inert])");
  const search = p.locator(".hero .primary");
  const start = (await search.boundingBox()).y;
  assert.equal(await section.locator(".finding").count(),countries.length);
  assert.equal(await section.locator(".carousel-controls button").count(),2);
  assert.ok(await p.locator(".stories + #countries + #headlines").count());
  for (let i=0; i<countries.length; ++i) {
    assert.equal(await section.locator(".position").innerText(),(i+1)+" / "+countries.length);
    assert.equal(await section.locator(".finding[inert][aria-hidden=true]").count(),countries.length-1);
    const id = await active.getAttribute("data-report");
    const rows = samples.filter(s=>s.report_id===id && s.lab_duplicate==="false");
    const country = rows[0].country;
    seen.add(country);
    const link = new URL(await active.locator(".chart-links a").getAttribute("href"),base);
    assert.equal(link.searchParams.get("country"),country);
    assert.equal(link.searchParams.get("report"),id);
    assert.equal(await active.locator(".marks i").count(),id==="bangladesh-2025" ? 161 : rows.length);
    assert.equal(await active.locator(".marks .high").count(),rows.filter(s=>s.above_90==="true").length);
    assert.equal(await active.locator(".marks .hatch").count(),rows.filter(s=>s.above_90==="unknown").length);
    assert.equal((await search.boundingBox()).y,start);
    await active.locator("summary").click();
    assert.ok(await active.locator("details p").isVisible());
    const links = await active.locator(".chart-links").boundingBox();
    const arrows = await section.locator(".study-controls").boundingBox();
    assert.ok(arrows.y >= links.y + links.height - 1);
    assert.ok(Math.abs(arrows.x + arrows.width / 2 - links.x - links.width / 2) < 1);
    await section.locator(".next").click();
    assert.equal(await section.locator("details[open]").count(),0);
  }
  assert.deepEqual([...seen].sort(),countries);
  assert.equal(await active.getAttribute("data-report"),"philippines-2023");
  assert.equal(await p.locator("#country").inputValue(),"");
  console.log("Seven independent featured studies, chart counts, report links and stable search layout passed.");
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
    await has(".finding:not([inert])","Philippines · 2023");
    assert.equal(await one("[data-country][aria-pressed=true]").getAttribute("data-country"),name);
    const study = one(".cohort:visible");
    await has(".cohort:visible h3",name);
    assert.equal(await study.getAttribute("data-report"),await one("[data-story]:visible").getAttribute("data-report"));
    assert.equal(await one(".all-country:visible").getAttribute("href"),"search.html?"+new URLSearchParams({country:name}));
    assert.equal(await one("#browse").getAttribute("href"),"search.html?"+new URLSearchParams({country:name}));
    const s = byId.get(await one(feature).getAttribute("data-id"));
    assert.equal(s.country,name);
    assert.ok(s.lab_duplicate==="false" && s.lead_ppm);
    assert.equal(s.limit_in_force_ppm ? s.above_limit : s.above_90,"true");
    assert.match(await brand.getAttribute("placeholder"),/^Try /);
    await has(feature,s.colour);
    assert.equal(await one(feature+" .sources a").nth(1).getAttribute("href"),s.source_url);
    if(name==="Indonesia"){
      await has("#overview","Indonesia · 2021");
      await has("#overview","78 of 101 above 90 ppm");
      await has("#overview","couldn’t confirm a legal limit for these samples at the time");
      assert.doesNotMatch(await one("#overview").innerText(),/violation|88 of/);
    }
    if(name==="Bangladesh") await has("#overview","68 of 161");
  }
  await newsLinks(p,go);
  await go("");
  await featuredStudies(p);
  await has(".finding h2","20 of 46 paint samples exceeded the lead limit.");
  await has(".lead","At least 43%");
  assert.equal(await one(".finding:not([inert]) .marks i").count(),46);
  assert.equal(await one(".finding:not([inert]) .marks .high").count(),20);
  assert.equal(await one(".finding:not([inert]) .marks .hatch").count(),26);
  await has(".mark-key","26 inconclusive");
  await one(".finding:not([inert]) summary").click();
  await has(".finding details","below 100 or 200 ppm");
  await has(".coverage-note","1,330 physical samples across 23 reports in 7 countries");
  const finding = await one(feature+" .sources a").first().getAttribute("href");
  const claim = await one(feature+" .sources a").last().getAttribute("href");
  await one(".finding:not([inert]) .chart-links a").click();
  await resultURL();
  await has("#result-count","46 matching samples");
  assert.ok((await one(visible).allTextContents()).every(t=>t.includes("philippines-2023")));
  await go(claim);
  assert.equal(await one(tableRow).count(),1);
  await has(tableRow,"78,000 ppm");
  await one(".tools .clear").click();
  assert.equal(await one(tableRow).count(),47);
  assert.equal(new URL(p.url()).search,"");
  await go(finding);
  await has("#result-count","1 matching sample");
  assert.equal(await one(visible).getAttribute("data-id"),"philippines-2023:PH-36");
  await has(visible,"78,000 ppm");
  await current(p,"Search Paints");
  await go("");
  await navigation(p);
  assert.equal(await country.inputValue(),"");
  await current(p,"Lead Paint Ledger home");
  assert.equal(countries.length,7);
  assert.equal(await one(".atlas svg").count(),1);
  assert.deepEqual((await one("#country option").allTextContents()).slice(1),countries);
  assert.deepEqual(await one("svg [data-country] text").allTextContents(),countries);
  assert.ok(await region("Indonesia").locator("path").count() >= 10);
  await one(".paint canvas").waitFor();
  for(const [width,height] of sizes){
    await p.setViewportSize({width,height});
    await fits(p);
    assert.equal(await one("nav>a:visible").count(),4);
    await headerFits(p);
    await one(".more summary").click();
    const popup = await one(".more-links").boundingBox();
    assert.ok(popup.x>=0 && popup.x+popup.width<=width+1);
    await p.mouse.click(3,3);
    assert.equal(await one(".more-links").isVisible(),false);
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
  // Switching between a single paint and a comparison changes the height
  // of the section above the map. The map must stay under the user's finger.
  await one("#countries").evaluate(node=>node.scrollIntoView());
  const mapY = (await one(".atlas svg").boundingBox()).y;
  for (const name of ["Sri Lanka","Nepal","Philippines"]) {
    await region(name).locator("text").tap();
    assert.ok(Math.abs((await one(".atlas svg").boundingBox()).y-mapY)<2);
    await countryState(name);
  }
  await region("Indonesia").locator("text").tap();
  await countryState("Indonesia");
  await brand.tap();
  async function emptySearch() {
    for (const value of ["   ",""]) {
      await brand.fill(value);
      await brand.click();
      await brand.press("ArrowDown");
      assert.equal(await one("#suggestions li").count(),0);
      assert.equal(await brand.getAttribute("aria-expanded"),"false");
    }
    assert.equal(await brand.getAttribute("placeholder"),"Try Ftalit");
    await brand.fill("Ftal");
    await has("#suggestions","Ftalit");
    assert.equal(await one("#suggestions li").count(),1);
    await brand.press("Escape");
    assert.equal(await one("#suggestions li").count(),0);
    await brand.fill("Ftal");
  }
  await emptySearch();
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
    await country.selectOption(name);
    await countryState(name);
    await brand.fill("  "+name.toUpperCase()+"  ");
    await has("#suggestions","Country · "+name);
    await one("#suggestions li").first().click();
    assert.equal(await brand.inputValue(),"");
    await countryState(name);
    await fits(p);
  }
  const panels = await one(".cohort").evaluateAll(items=>items.map(item=>({
    country:item.closest("[data-overview]").dataset.overview, report:item.dataset.report,
    copy:item.textContent, url:item.querySelector("a").getAttribute("href")
  })));
  const groups = new Set(samples.map(s=>s.country+"/"+s.report_id));
  assert.equal(panels.length,groups.size);
  for(const panel of panels) {
    const {country,report,copy,url} = panel;
    assert.ok(groups.delete(country+"/"+report));
    const rows = expected(country).filter(s=>s.lab_duplicate!=="true" && s.report_id===report);
    const n = report==="bangladesh-2025" ? 161 : rows.length;
    const high = rows.filter(s=>s.above_90==="true").length;
    const unknown = rows.filter(s=>s.above_90==="unknown").length;
    assert.ok(copy.includes(high+" of "+n+" above 90 ppm"),report);
    assert.ok(copy.includes(Math.round(high*100/n)+"%"));
    if (unknown) assert.ok(copy.includes(unknown+" inconclusive"));
    assert.equal(url,"search.html?"+new URLSearchParams({country,report}));
    assert.equal(await one('[data-story="'+country+'"][data-report="'+report+'"]').count(),1);
  }
  await country.selectOption("Bangladesh");
  await has(".cohort:visible a","View 68 published sample records");
  await country.selectOption("Nepal");
  const picker = one(".study-select:visible");
  await has(".cohort:visible","30 of 62");
  await picker.focus();
  await picker.selectOption("nepal-spray-2021");
  await has(".cohort:visible","7 of 21");
  await has(".cohort:visible","Spray");
  assert.equal(await picker.evaluate(el=>el===document.activeElement),true);
  await p.goBack();
  await has(".cohort:visible","30 of 62");
  await p.goForward();
  await has(".cohort:visible","7 of 21");
  await p.reload();
  await countryState("Nepal");
  await one(".cohort:visible a").click();
  await resultURL();
  await has("#result-count","21 matching samples");
  assert.equal(await one("#report").inputValue(),"nepal-spray-2021");
  await one("#report").selectOption("nepal-2021");
  await has("#result-count","62 matching samples");
  await one("#next").click();
  await p.reload();
  await has("#result-count","51–62");
  assert.equal(await one("#report").inputValue(),"nepal-2021");
  await country.selectOption("Indonesia");
  await has("#result-count","101 matching samples");
  await go("");
  console.log("All country-study counts and links, Nepal study switching, Back, Forward and pagination passed.");
  await region("Kenya").press("Enter");
  await countryState("Kenya");
  await region("Indonesia").press("Space");
  await countryState("Indonesia");
  await region("Kenya").press("Space");
  await region("Indonesia").locator("circle").click();
  await countryState("Indonesia");
  await screenshot(p,"indonesia",true);
  await one(".primary").click();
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
  console.log("Map, country menu, touch, suggestions and keyboard passed. 101 distinct Indonesia samples, 78 above 90.");
  await go("?country=Philippines");
  await has(feature,"PH-36");
  await has(feature,"78,000 ppm");
  await has(feature,"7 May 2022");
  await has(feature,"Lead Free");
  await has(feature,"Report PDF p. 30");
  const yellow = await one(feature+" .aerosol").evaluate(el=>getComputedStyle(el).getPropertyValue("--shade"));
  await one("[data-story=Philippines]:visible input:checked").press("ArrowRight");
  await has(feature,"PH-35");
  await has(feature,"13,000 ppm");
  await has(feature,"7 Sep 2021");
  await one(feature+" canvas").waitFor();
  assert.equal(await one(".paint canvas").count(),1);
  assert.notEqual(yellow,await one(feature+" .aerosol").evaluate(el=>getComputedStyle(el).getPropertyValue("--shade")));
  await screenshot(p,"green",true);
  await one("[data-story=Philippines]:visible input:checked").press("ArrowLeft");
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
  await has("#retry","Browse all tested paints in Indonesia");
  await one(".primary").click();
  await has("#result-count","101 matching samples");
  await emptySearch();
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
  for (const [name,target] of primary) {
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
    ["philippines-2023:PH-06","Inconclusive at 90 ppm"],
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
  await go("search.html?country=Bangladesh&year=2025&ref=news#results");
  assert.equal(new URL(p.url()).searchParams.get("ref"),"news");
  assert.equal(new URL(p.url()).hash,"#results");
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
  await go("methods.html");
  await has("#methods","How we checked the data");
  await one('a[href$="#check-south-asia-2011"]').click();
  await p.waitForURL("**/validation.html#check-south-asia-2011",{waitUntil:"load"});
  await has("#check-south-asia-2011","exactly 90 ppm");
  await go("validation.html?view=reports");
  await one("#validation .tools button").filter({hasText:"Differs"}).click();
  assert.equal(await one("#validation tbody tr:visible").count(),4);
  await has("#check-south-asia-2011","3.74 percentage points");
  await has("#check-india-2020","13.38 percentage points");
  await has("#check-kenya-2017","Still unresolved");
  await one("#validation .tools button").filter({hasText:"Matches"}).click();
  assert.equal(await one("#validation tbody tr:visible").count(),reports.size-4);
  await one("#validation .tools button").filter({hasText:"In Oct 2024 IPEN DB"}).click();
  assert.equal(await one("#validation tbody tr:visible").count(),5);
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
  const ranking = JSON.parse(fs.readFileSync(path.join(docs,"../data/retest_radar.json"),"utf8"))
    .filter(row=>row.follow_up_candidate);
  const shortlist = one("#shortlist tbody tr");
  assert.equal(ranking.length,134);
  assert.equal(await shortlist.count(),ranking.length);
  const listed = await shortlist.evaluateAll(rows=>rows.map(node=>({
    key:node.dataset.search,year:parseInt(node.cells[2].innerText),ratio:node.cells[3].innerText,
    reports:[...node.cells[5].querySelectorAll(":scope > a")].map(a=>a.href)
  })));
  for (const [i,row] of listed.entries()) {
    if (i) assert.ok(row.year>=listed[i-1].year);
    assert.ok(!row.key.endsWith(" Bangladesh") || row.year!==2025);
    const index = ranking.findIndex(r=>r.brand+" "+r.country===row.key && r.last_test_year===row.year &&
      row.ratio===r.last_above_count+" of "+r.last_test_rows && r.test_sources.every(t=>row.reports.includes(t[2])));
    assert.notEqual(index,-1,row.key);
    ranking.splice(index,1);
  }
  const filter = one("#shortlist .tools input");
  await filter.fill("India");
  assert.ok((await one("#shortlist "+tableRow).allInnerTexts()).every(t=>t.includes("India")));
  await filter.fill("zzzz-not-found");
  await has("#shortlist output","No matches");
  await one("#shortlist .clear").click();
  assert.equal(await one("#shortlist "+tableRow).count(),134);
  await screenshot(p,"retest");
  await has("main","PH-24");
  await one("#histories .tools input").fill("Spark");
  await has("#histories "+tableRow,"118,417");
  await go("label-vs-lab.html");
  await has("h1","Label Claims vs Results");
  assert.equal(await one(tableRow).count(),47);
  for (const [status,n] of Object.entries({over:6,within:9,unclear:4,neutral:28})) {
    assert.equal(await one('tr[data-verdict="'+status+'"]').count(),n);
  }
  const rendered = await one(tableRow).evaluateAll(rows=>rows.map(r=>({
    id:r.dataset.id,label:r.cells[2].innerText,reading:r.cells[3].innerText,
    legal:r.cells[4].innerText.includes("Above the legal limit at purchase"),
    verdict:r.cells[4].querySelector("strong").innerText,
    source:r.cells[5].querySelector("a").href
  })));
  for (const row of rendered) {
    const s = byId.get(row.id);
    assert.ok(row.label.includes(s.label_claim));
    assert.equal(row.reading,s.lead_ppm_raw+" ppm");
    assert.equal(row.source,s.source_url);
    assert.equal(row.legal,!!s.limit_in_force_ppm && s.above_limit==="true");
    assert.ok(row.verdict.includes({
      "Exceeds stated limit":"Above label limit","Within stated limit":"Within label limit",
      "Inconclusive":"Can’t tell from this result","":"No number on label"
    }[s.claim_verdict]));
  }
  const query = one("#claims input[type=search]");
  for (const term of ["Sun Gold","Philippines","PH-36","No added lead","IND-401"]) {
    await query.fill(term);
    assert.ok(await one(tableRow).count()>0,term);
    assert.ok((await one(tableRow).allTextContents()).every(t=>t.toLowerCase().includes(term.toLowerCase())));
  }
  await has(tableRow,"Can’t tell from this result");
  await query.fill("BGD-328");
  await one("#claims input[type=checkbox]").check();
  await has("#claims output","No matches");
  await one("#claims .clear").click();
  assert.equal(await one(tableRow).count(),47);
  await screenshot(p,"claims");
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
      "label-vs-lab":"Label Checks","retest-radar":retest,screening:"XRF screening"})[page] || "Database");
    for(const [width] of sizes){
      await p.setViewportSize({width,height:844});
      await fits(p);
      await headerFits(p);
      if (width===390 || width===320) await screenshot(p,page+"-"+width);
    }
  }
  const plain = await b.newPage({javaScriptEnabled:false});
  observe(plain);
  await plain.goto(new URL("search.html",base).href);
  assert.equal(await plain.locator(visible).count(),samples.length);
  assert.equal(await plain.locator(".mast nav a:visible").count(),4);
  await plain.goto(base);
  assert.equal(await plain.locator(".clipping h3:visible").count(),4);
  assert.equal(await plain.locator(".clipping a:visible").count(),4);
  assert.equal(await plain.locator(".follow a:visible").count(),4);
  assert.equal(await plain.locator("#countries a:visible").count(),2);
  await plain.close();
  assert.deepEqual(errors,[]);
  console.log("Evidence, forms, history, tables, downloads, no-script fallback and responsive navigation passed. No page errors.");
}

(async()=>{
  const channel = process.env.BROWSER_CHANNEL || (process.platform === "win32" ? "msedge" : undefined);
  const browser = await chromium.launch({channel,headless:true});
  try { await carousel(browser); await tests(browser); } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exitCode=1});
