/* Actual dynamic UI: background PNG + independently clipped fill texture. No frame swapping. */
(function(global){
'use strict';
const CONFIG={
  "time": {
    "asset": "Assets/UI/HUD/time_progress_bar.png",
    "canvas": [
      2172,
      724
    ],
    "viewBox": [
      140,
      260,
      1895,
      205
    ],
    "track": [
      186,
      310,
      1798,
      102
    ],
    "axis": "horizontal"
  },
  "order": {
    "asset": "Assets/UI/Orders/progress_bar.png",
    "canvas": [
      2172,
      724
    ],
    "viewBox": [
      110,
      235,
      1955,
      250
    ],
    "track": [
      164,
      295,
      1840,
      136
    ],
    "axis": "horizontal"
  },
  "patience": {
    "asset": "Assets/UI/Orders/patience_bar.png",
    "canvas": [
      1024,
      1536
    ],
    "viewBox": [
      375,
      125,
      275,
      1285
    ],
    "track": [
      438,
      193,
      146,
      1083
    ],
    "axis": "vertical"
  }
};
const NS='http://www.w3.org/2000/svg';let serial=0;
function clamp(v,min=0,max=1){v=Number(v);return Number.isFinite(v)?Math.max(min,Math.min(max,v)):min}
function el(tag,attrs){const n=document.createElementNS(NS,tag);Object.entries(attrs||{}).forEach(([k,v])=>n.setAttribute(k,v));return n}
function createBar(host,type,base='../'){
 const c=CONFIG[type];if(!c)throw Error('Unknown bar '+type);
 const id='bar-'+(++serial),[x,y,w,h]=c.track;
 const svg=el('svg',{viewBox:c.viewBox.join(' '),role:'progressbar','aria-valuemin':0,'aria-valuemax':100,'aria-label':type});
 svg.style.width='100%';svg.style.height='100%';svg.style.display='block';
 const defs=el('defs'),round=el('clipPath',{id:id+'-round'}),rect=el('rect',{x,y,width:w,height:h,rx:Math.min(w,h)/2});
 round.append(rect);defs.append(round);
 const amount=el('clipPath',{id:id+'-amount'}),amountRect=el('rect',{x,y,width:0,height:h});
 amount.append(amountRect);defs.append(amount);svg.append(defs);
 svg.append(el('image',{href:base+c.asset,x:0,y:0,width:c.canvas[0],height:c.canvas[1]}));
 const outer=el('g',{'clip-path':'url(#'+id+'-round)'}),inner=el('g',{'clip-path':'url(#'+id+'-amount)'});
 inner.append(el('image',{href:base+'Assets/UI/Dynamic/fill_green_texture.png',x,y,width:w,height:h,preserveAspectRatio:'none'}));outer.append(inner);svg.append(outer);host.replaceChildren(svg);
 let value=0;
 function setValue01(v){value=clamp(v);if(c.axis==='vertical'){amountRect.setAttribute('x',x);amountRect.setAttribute('width',w);amountRect.setAttribute('y',y+h*(1-value));amountRect.setAttribute('height',h*value)}else{amountRect.setAttribute('width',w*value)}
 svg.setAttribute('aria-valuenow',Math.round(value*100));return value}
 return {setValue01,getValue01:()=>value,svg};
}
function setCounter(node,value){const n=Math.round(clamp(value,0,Number.MAX_SAFE_INTEGER));node.textContent=String(n);return n}
global.AbuDynamicUI={CONFIG,clamp,createBar,setCounter};
if(typeof module!=='undefined')module.exports={clamp,CONFIG};
})(typeof window!=='undefined'?window:globalThis);

