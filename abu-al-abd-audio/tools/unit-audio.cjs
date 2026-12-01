const assert=require('assert');
const fs=require('fs');
let storage={};global.localStorage={getItem:k=>storage[k],setItem:(k,v)=>storage[k]=v};global.document={hidden:false,addEventListener(){},removeEventListener(){}};
class Param{value=1;setTargetAtTime(){}setValueAtTime(){}linearRampToValueAtTime(){}cancelAndHoldAtTime(){}}
class Node{gain=new Param();threshold=new Param();knee=new Param();ratio=new Param();playbackRate=new Param();connect(){}disconnect(){}start(){}stop(){queueMicrotask(()=>this.onended?.());}}
class Context{state='suspended';currentTime=0;destination={};createGain(){return new Node()}createDynamicsCompressor(){return new Node()}createBufferSource(){return new Node()}async resume(){this.state='running'}async suspend(){this.state='suspended'}async close(){this.state='closed'}async decodeAudioData(){return {duration:1}}}
global.AudioContext=Context;
const {AudioManager}=require('../outputs/abu-al-abd-audio/preview/compiled/AudioManager');
const manifest=JSON.parse(fs.readFileSync('outputs/abu-al-abd-audio/public/assets/audio/manifest.json'));
(async()=>{const a=new AudioManager(manifest,'/',async()=>new ArrayBuffer(8)),checks=[];
assert.equal(await a.play('ui_click'),false);checks.push('gesture gate');await a.unlock();await a.setScene('gameplay');assert.equal(a.status.loops.length,4);await a.play('amb_rotisserie');assert.equal(a.status.loops.length,4);checks.push('scene loops and deduplication');
await a.pause('game',true);await a.pause('visibility',true);await a.pause('visibility',false);assert.equal(a.status.state,'suspended');await a.pause('game',false);assert.equal(a.status.state,'running');checks.push('independent pause reasons');
for(const difficulty of ['easy','medium','hard']){await a.setScene('gameplay');const events=[];a.emit=async e=>{events.push(e);return true};let ended=0;a.onDayEnd=()=>ended++;a.beginDay(45,difficulty);for(const t of [31,29,19,14,4.9,4.8,3.9,0,0])a.updateTimer(t);await new Promise(r=>setTimeout(r,5));assert.equal(events.filter(e=>e==='TIMER_WARNING').length,1);assert.equal(events.filter(e=>e==='TIMER_FINAL').length,1);assert.equal(events.filter(e=>e==='TIMER_ZERO').length,1);assert.equal(ended,1);checks.push('timer '+difficulty+' one-shot thresholds and day end');}
await a.setScene('menu');const events=[];a.emit=async e=>{events.push(e);return true};a.beginDay(45);a.updateTimer(0);assert(!events.includes('TIMER_ZERO'));checks.push('menu suppresses timer');
a.setVolume('music',.2);assert.equal(JSON.parse(storage['abu-audio-v1']).music,.2);checks.push('settings persistence');a.stopAll();await new Promise(r=>setTimeout(r,5));assert.equal(a.status.active,0);checks.push('stop cleanup');await a.dispose();assert.equal(a.status.state,'closed');checks.push('dispose');
const report={mode:'Unit tests with mocked Web Audio; not real browser playback',checks,passed:checks.length,browserTest:'Edge failed to launch (crashpad named-pipe error). No browser playback or screenshots verified.',typescript:'strict compile passed for manager and React example'};fs.writeFileSync('outputs/abu-al-abd-audio/design/runtime-validation.json',JSON.stringify(report,null,2));console.log(report);
})().catch(e=>{console.error(e);process.exit(1)});
