// Optional asset build after changing the pigment palette or the brush.
// Normal builds use the small committed sprite and do not require a browser.
const {chromium} = require("playwright");
const {execFileSync} = require("node:child_process");
const fs = require("node:fs");

async function draw() {
  const colours = JSON.parse(execFileSync("python", ["-c",
    "from pipeline.explore import SWATCHES; import json; print(json.dumps(SWATCHES))"]));
  const channel = process.env.BROWSER_CHANNEL || (process.platform === "win32" ? "msedge" : undefined);
  const browser = await chromium.launch({channel});
  try {
    const page = await browser.newPage();
    await page.addScriptTag({path:"docs/paint.js"});
    const png = await page.evaluate(palette => {
      const canvas = document.createElement("canvas");
      canvas.width = 84;
      canvas.height = 56 * palette.length;
      const ctx = canvas.getContext("2d");
      ctx.imageSmoothingQuality = "high";
      ctx.shadowColor = "#352602ad";
      ctx.shadowBlur = 2.5;
      ctx.shadowOffsetY = 1;
      palette.forEach((hex,i)=>{
        const stroke = paintStroke(hex, 36);
        ctx.drawImage(stroke, 1, 56*i+5, 82, 46);
      });
      return canvas.toDataURL().split(",")[1];
    },colours);
    fs.writeFileSync("docs/swatches.png",Buffer.from(png,"base64"));
  } finally {
    await browser.close();
  }
}
draw().catch(error=>{console.error(error);process.exitCode=1});
