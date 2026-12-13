"use strict";
// Render only the visible specimen. Heights, fractures and lighting adapted
// from the team's Ledger Paint Study. No photography or external assets.
function paintStroke(hex, seed) {
  const width=1040,height=580;
  const field=new Float32Array(width*height);
  const pigment=hex.match(/[0-9a-f]{2}/gi).map(x=>parseInt(x,16));
  const out=document.createElement('canvas');
  out.width=width; out.height=height;
  const ctx=out.getContext('2d');
  const pixels=ctx.createImageData(width,height), rgba=pixels.data;
  const rnd=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  const values=Float32Array.from({length:65536},()=>rnd()-.5);
  const clamp=t=>Math.min(1,Math.max(0,t));
  const ease=t=>t*t*(3-2*t);
  function grain(t){
    const j=Math.floor(t), a=values[j&65535];
    return a+(values[(j+1)&65535]-a)*ease(t-j);
  }
  // Work in brush coordinates, allowing individual bristles to change direction.
  for(let y=1, i=width+1;y<height-1;y++,i+=2)for(let x=1;x<width-1;x++,i++){
    const dx=x-510,dy=y-294;
    const u=dx*.947-dy*.321,v=dy*.947+dx*.321;
    const run=(u+470)/940;
    const t=v+20*Math.sin(run*4.8)+13*Math.sin(2.3*run+.7)+
        (run-.5)*grain(v*.024+620)*7+grain(u*.017+21)*2+grain(u*.11+8)*.6;
    const fuzz=values[(i*17)&65535];
    const edge=grain(t*.055+200)*20+grain(t*.25+300)*9+grain(t*.65+40)*5;
    const left=u+448-(t*t*.0039)+edge*.64+grain(t*.012+44)*24;
    const right=413-u+grain(t*.031+17)*116+edge*1.8+grain(t*.48+9)*26+grain(t*.006+63)*81;
    const top=t+144+31*grain(u*.007+20)+8*grain(u*.04+863)+4*grain(u*.24+49);
    const base=145-t-16*run+21*grain(u*.011+66)+6*grain(u*.073+81)+3*grain(u*.3+6);
    const d=Math.min(left,right,top,base)+fuzz*3;
    if(d<=0)continue;
    const ridges=grain(t*.023+22)*5+grain(t*.089+450)*2.4+grain(t*.24+7)*1.05+
                  grain(t*.48+85)*.44;
    const lift=4+Math.min(1,left/110)*6+4*grain(t*.009+98)+4*grain(u*.006+44);
    const knife=8*Math.exp(-Math.pow((left-12)/14,2))+5*Math.exp(-Math.pow((base-9)/11,2));
    const ridgeTaper=.57+1.1*run+grain(u*.009+50)*.55;
    const thickness=(lift+knife+ridges*ridgeTaper+fuzz*.25)*Math.sqrt(clamp(d/13));
    field[i]=Math.max(.15,thickness*clamp(right/121+.14));
  }
  // A handful of narrow, branching fractures in the cured surface of the paint simulator.
  const mask=document.createElement('canvas'); mask.width=width;mask.height=height;
  const pen=mask.getContext('2d');
  pen.lineJoin='round';
  function fissure(points,weight){
    pen.beginPath();pen.lineWidth=weight;
    pen.moveTo(...points[0]);
    function jag(a,b,c,d){
      if(Math.abs(c-a)+Math.abs(d-b)<6){pen.lineTo(c,d);return;}
      const x=(a+c)*.5+(d-b)*(rnd()-.5)*.3,y=(b+d)*.5+(a-c)*(rnd()-.5)*.3;
      jag(a,b,x,y);jag(x,y,c,d);
    }
    for(let j=1;j<points.length;j++)jag(...points[j-1],...points[j]);
    pen.stroke();
  }
  fissure([[157,548],[179,429],[214,390],[201,363],[226,332],[237,276],[205,207]],3);
  fissure([[214,390],[265,387],[294,361],[352,359],[377,321]],1.8);
  fissure([[265,387],[291,411],[319,419],[327,485]],2.2);
  fissure([[226,332],[166,305],[112,324],[52,312]],2);
  fissure([[813,379],[752,283],[761,262],[741,235],[791,184]],1.9);
  fissure([[752,283],[696,276],[665,300],[623,294]],1);
  const splits=pen.getImageData(0,0,width,height).data;
  for(let i=0;i<field.length;i++)if(splits[i*4+3])field[i]*=1-splits[i*4+3]/255;
  for(let i=width;i<field.length-width;i++){
    if(field[i]===0)continue;
    const ax=(field[i+1]-field[i-1])*.49,ay=(field[i+width]-field[i-width])*.49;
    const n=1/Math.sqrt(1+ax*ax+ay*ay), light=Math.max(0,(.26*ax+.55*ay+.79)*n);
    const highlight=Math.pow(Math.max(0,(.141*ax+.291*ay+.946)*n),26);
    const diffuse=.51+.56*light+values[(i*29)&65535]*.037;
    for(let c=0;c<3;c++)rgba[i*4+c]=pigment[c]*diffuse+(255-pigment[c])*.25*highlight;
    rgba[i*4+3]=255;
  }
  ctx.putImageData(pixels,0,0);
  return out;
}

function renderSpecimen() {
  const panel = document.querySelector('[data-story]:not([hidden]) .feature:not([hidden]) .paint');
  if (!panel || panel.querySelector('canvas') || !document.createElement('canvas').getContext('2d')) return;
  document.querySelector('.paint canvas')?.remove();
  const colour = getComputedStyle(panel).getPropertyValue('--shade').trim();
  const id = panel.closest('article').dataset.id;
  const seed = Array.from(id).reduce((n,c) => (n*31+c.charCodeAt(0)) >>> 0, 7);
  panel.append(paintStroke(colour, seed));
}
requestAnimationFrame(renderSpecimen);
document.addEventListener('specimen', () => requestAnimationFrame(renderSpecimen));
