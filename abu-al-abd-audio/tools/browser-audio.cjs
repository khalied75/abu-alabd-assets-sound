const {chromium}=require('./audio-tools/node_modules/playwright');
const path=require('path'),fs=require('fs');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 const page=await browser.newPage({viewport:{width:1440,height:1100}});const errors=[];page.on('pageerror',e=>errors.push(String(e)));
 await page.goto('file:///'+path.resolve('outputs/abu-al-abd-audio/preview/index.html').replaceAll('\\','/'));
 await page.click('#unlock');
 const results=await page.evaluate(async()=>{
  const a=window.audio,m=window.AUDIO_MANIFEST,out={};
  await a.preload(m.sounds.map(s=>s.id));out.decoded=m.sounds.length;
  await a.setScene('gameplay');out.gameplayLoops=a.status.loops.length;
  await a.play('amb_rotisserie');out.loopDedupe=a.status.loops.filter(id=>id==='amb_rotisserie').length===1;
  await a.pause('game',true);await a.pause('visibility',true);await a.pause('visibility',false);out.pauseRetained=a.status.state==='suspended';await a.pause('game',false);out.resumed=a.status.state==='running';
  const old=a.emit.bind(a),events=[];a.emit=async name=>{events.push(name);return true;};
  let ended=0;a.onDayEnd=()=>ended++;
  out.timer={};
  for(const difficulty of ['easy','medium','hard']){await a.setScene('gameplay');events.length=0;a.beginDay(45,difficulty);a.updateTimer(31);a.updateTimer(29);a.updateTimer(19);a.updateTimer(14);a.updateTimer(4.9);a.updateTimer(4.8);a.updateTimer(3.9);a.updateTimer(0);a.updateTimer(0);await new Promise(r=>setTimeout(r,40));out.timer[difficulty]=[...events];}
  out.dayEnds=ended;await a.setScene('menu');events.length=0;a.beginDay(45);a.updateTimer(0);out.menuSuppressesTimer=!events.includes('TIMER_ZERO');a.emit=old;
  a.setVolume('music',.2);out.volumePersisted=JSON.parse(localStorage.getItem('abu-audio-v1')).music===.2;
  a.stopAll();await new Promise(r=>setTimeout(r,100));out.stopped=a.status.active===0;
  return out;
 });
 await page.screenshot({path:'outputs/abu-al-abd-audio/design/preview-desktop.png'});
 await page.setViewportSize({width:390,height:844});await page.screenshot({path:'outputs/abu-al-abd-audio/design/preview-mobile.png'});
 results.errors=errors;fs.writeFileSync('outputs/abu-al-abd-audio/design/browser-validation.json',JSON.stringify(results,null,2));console.log(JSON.stringify(results,null,2));await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
