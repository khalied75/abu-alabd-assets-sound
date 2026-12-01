export interface Sound { id:string; path:string; fallback:string; category:string; volume:number; loop:boolean; variationGroup:string; priority:number; cooldownMs:number; pitchVariation:number; }
export interface Manifest { sounds:Sound[]; events:Record<string,string[]>; defaults:Record<string,number>; }
type Voice={sound:Sound; source:AudioBufferSourceNode; gain:GainNode; stopping:boolean};
export class AudioManager {
  context?:AudioContext; private master?:GainNode; private buses=new Map<string,GainNode>();
  private cache=new Map<string,Promise<AudioBuffer>>(); private voices=new Set<Voice>();
  private pending=new Set<string>(); private cooldown=new Map<string,number>(); private previous=new Map<string,string>();
  private reasons=new Set<string>(); private generation=0; private sceneGeneration=0; private muted=false;
  private preferences:Record<string,number>; private scene=''; private timerPrevious=Infinity; private dayEnded=true;
  private difficulty:'easy'|'medium'|'hard'='medium'; private disposed=false;
  onDayEnd?:()=>void;
  constructor(public manifest:Manifest,private baseURL='/',private bytes?:(sound:Sound)=>Promise<ArrayBuffer>) {
    this.preferences={...manifest.defaults};
    try { const saved=JSON.parse(localStorage.getItem('abu-audio-v1')||'null'); if(saved){for(const k in this.preferences)if(typeof saved[k]==='number')this.preferences[k]=Math.max(0,Math.min(1,saved[k]));this.muted=saved.muted===true;} } catch {}
    document.addEventListener('visibilitychange',this.visibility);
    if(document.hidden)this.reasons.add('visibility');
  }
  private visibility=()=>{void this.pause('visibility',document.hidden);};
  async unlock(){
    if(this.disposed)return;
    if(!this.context){
      this.context=new AudioContext(); this.master=this.context.createGain();
      const limiter=this.context.createDynamicsCompressor();limiter.threshold.value=-8;limiter.knee.value=6;limiter.ratio.value=8;
      this.master.connect(limiter);limiter.connect(this.context.destination);
      for(const key of Object.keys(this.manifest.defaults).filter(k=>k!=='master')){const bus=this.context.createGain();bus.connect(this.master);this.buses.set(key,bus);}
      this.applyVolumes();
    }
    if(!this.reasons.size)await this.context.resume();else await this.context.suspend();
  }
  private applyVolumes(){if(!this.context)return;const t=this.context.currentTime;
    this.master!.gain.setTargetAtTime(this.muted?0:this.preferences.master,t,.025);
    for(const [key,bus]of this.buses)bus.gain.setTargetAtTime(this.preferences[key]??.7,t,.025);
    this.duck();
  }
  private save(){try{localStorage.setItem('abu-audio-v1',JSON.stringify({...this.preferences,muted:this.muted}));}catch{}}
  setVolume(category:string,value:number){if(category in this.preferences&&Number.isFinite(value)){this.preferences[category]=Math.min(1,Math.max(0,value));this.applyVolumes();this.save();}}
  setMuted(value:boolean){this.muted=value;this.applyVolumes();this.save();}
  get settings(){return {...this.preferences,muted:this.muted};}
  get status(){return {state:this.context?.state??'locked',active:this.voices.size,loops:[...this.voices].filter(v=>v.sound.loop&&!v.stopping).map(v=>v.sound.id),paused:[...this.reasons]};}
  async load(sound:Sound):Promise<AudioBuffer>{
    if(!this.context)throw new Error('Call unlock() from a user gesture first.');
    if(!this.cache.has(sound.id))this.cache.set(sound.id,(async()=>{
      if(this.bytes)return this.context!.decodeAudioData(await this.bytes(sound));
      let last:unknown;
      for(const path of [sound.path,sound.fallback])try{const response=await fetch(this.baseURL.replace(/\/$/,'')+'/'+path);if(!response.ok)throw new Error(String(response.status));return await this.context!.decodeAudioData(await response.arrayBuffer());}catch(e){last=e;}
      throw last;
    })().catch(e=>{this.cache.delete(sound.id);throw e;}));
    return this.cache.get(sound.id)!;
  }
  async preload(ids:string[]){for(const id of ids){const sound=this.manifest.sounds.find(s=>s.id===id);if(sound)await this.load(sound);}}
  async play(id:string,fadeIn=0):Promise<boolean>{
    const sound=this.manifest.sounds.find(s=>s.id===id);const ctx=this.context;
    if(!sound||!ctx||ctx.state!=='running'||this.reasons.size||this.disposed)return false;
    const group=sound.variationGroup,now=performance.now();
    if(now-(this.cooldown.get(group)??-Infinity)<sound.cooldownMs)return false;
    if(sound.loop&&(this.pending.has(id)||[...this.voices].some(v=>v.sound.id===id&&!v.stopping)))return false;
    this.cooldown.set(group,now);this.pending.add(id);const epoch=this.generation;
    let buffer:AudioBuffer;
    try{buffer=await this.load(sound);}finally{this.pending.delete(id);}
    if(epoch!==this.generation||this.reasons.size||ctx.state!=='running')return false;
    const same=[...this.voices].filter(v=>!v.stopping&&v.sound.variationGroup===group);
    if(same.length>=2)this.stopVoice(same[0],.02);
    const active=[...this.voices].filter(v=>!v.stopping);
    if(active.length>=12){const victim=active.filter(v=>!v.sound.loop).sort((a,b)=>a.sound.priority-b.sound.priority)[0];if(!victim||victim.sound.priority>sound.priority)return false;this.stopVoice(victim,.02);}
    const source=ctx.createBufferSource(),gain=ctx.createGain();source.buffer=buffer;source.loop=sound.loop;
    source.playbackRate.value=1+(Math.random()*2-1)*sound.pitchVariation;
    const volume=sound.volume/(this.manifest.defaults[sound.category]||1);
    gain.gain.setValueAtTime(fadeIn?0:volume,ctx.currentTime);if(fadeIn)gain.gain.linearRampToValueAtTime(volume,ctx.currentTime+fadeIn);
    source.connect(gain);gain.connect(this.buses.get(sound.category)||this.master!);
    const voice:Voice={sound,source,gain,stopping:false};this.voices.add(voice);
    source.onended=()=>{source.disconnect();gain.disconnect();this.voices.delete(voice);this.duck();};
    source.start();this.duck();return true;
  }
  private duck(){const bus=this.buses.get('music');if(!bus||!this.context)return;const speaking=[...this.voices].some(v=>!v.stopping&&['character','timer'].includes(v.sound.category));bus.gain.setTargetAtTime(this.preferences.music*(speaking?.55:1),this.context.currentTime,.12);}
  private stopVoice(v:Voice,fade=.08){if(v.stopping)return;v.stopping=true;const t=this.context!.currentTime;v.gain.gain.cancelAndHoldAtTime(t);v.gain.gain.linearRampToValueAtTime(0,t+fade);v.source.stop(t+fade+.005);this.duck();}
  stop(id:string){for(const v of this.voices)if(v.sound.id===id)this.stopVoice(v);}
  stopAll(){this.generation++;this.sceneGeneration++;this.pending.clear();for(const v of this.voices)this.stopVoice(v,.02);this.scene='';}
  async pause(reason='game',paused=true){
    this.generation++;
    if(paused){this.reasons.add(reason);for(const v of this.voices)if(!v.sound.loop)this.stopVoice(v,0);}else this.reasons.delete(reason);
    if(this.context){if(this.reasons.size)await this.context.suspend();else await this.context.resume();}
  }
  async emit(event:string){const options=this.manifest.events[event];if(!options?.length)return false;const choices=options.filter(id=>id!==this.previous.get(event));const id=(choices.length?choices:options)[Math.floor(Math.random()*(choices.length||options.length))];this.previous.set(event,id);return this.play(id);}
  async customer(type:string,state:'order'|'happy'|'impatient'|'angry'|'thanks'|'disappointed'){
    const group=type+'_'+state;const options=this.manifest.sounds.filter(s=>s.variationGroup===group).map(s=>s.id);if(!options.length)return false;
    const choices=options.filter(id=>id!==this.previous.get(group));const id=(choices.length?choices:options)[0];this.previous.set(group,id);return this.play(id);
  }
  async setScene(scene:'menu'|'gameplay'|'pressure'|'results'|'shop'){
    if(this.scene===scene)return;const token=++this.sceneGeneration;this.generation++;this.scene=scene;
    for(const v of this.voices)if(v.sound.loop)this.stopVoice(v,.45);
    await this.play('music_'+scene,.65);if(token!==this.sceneGeneration)return;
    if(scene==='gameplay'||scene==='pressure')await Promise.all(['amb_rotisserie','amb_restaurant','amb_street'].map(id=>this.play(id,.5)));
  }
  beginDay(seconds:number,difficulty:'easy'|'medium'|'hard'='medium'){this.timerPrevious=Math.max(0,seconds);this.dayEnded=false;this.difficulty=difficulty;void this.emit('TIMER_START');}
  updateTimer(remaining:number){
    if(!Number.isFinite(remaining)||this.dayEnded||this.reasons.size||!['gameplay','pressure'].includes(this.scene))return;
    const current=Math.max(0,remaining),previous=this.timerPrevious;this.timerPrevious=current;
    if(current>previous)return;
    if(current===0){this.dayEnded=true;void this.setScene('results').then(()=>this.emit('TIMER_ZERO'));this.onDayEnd?.();return;}
    const warning={easy:30,medium:20,hard:15}[this.difficulty];
    if(previous>5&&current<=5)void this.emit('TIMER_FINAL');
    else if(previous>warning&&current<=warning)void this.emit('TIMER_WARNING');
    else if(Math.ceil(current)<Math.ceil(previous)&&current<=({easy:3,medium:5,hard:10}[this.difficulty]))void this.emit('TIMER_TICK');
  }
  async dispose(){this.disposed=true;document.removeEventListener('visibilitychange',this.visibility);this.stopAll();await this.context?.close();this.cache.clear();}
}
