"""Original, deterministic sound design + licensed Kenney derivatives. No voice cloning."""
from pathlib import Path
import sys, json, shutil, hashlib, math, subprocess
sys.path.insert(0,str(Path('work/audio-python').resolve()))
import numpy as np
import soundfile as sf
import imageio_ffmpeg
from scipy.signal import butter, sosfilt, resample_poly

ROOT=Path('outputs/abu-al-abd-audio'); AUDIO=ROOT/'public/assets/audio'; SR=44100
ART=Path('outputs/abu-al-abd-landscape'); RNG=np.random.default_rng(81262)
ENTRIES=[]; EVENTS={}; AUDIT=[]
for p in [AUDIO,ROOT/'src/audio',ROOT/'preview',ROOT/'design',ROOT/'tools']:p.mkdir(parents=True,exist_ok=True)
def filt(x,cut=6000,kind='lowpass'):
    return sosfilt(butter(2,cut,kind,fs=SR,output='sos'),x,axis=0)
def env(n,attack=.005,release=.04):
    e=np.ones(n);a=min(n//2,int(attack*SR));r=min(n//2,int(release*SR))
    if a:e[:a]=np.sin(np.linspace(0,np.pi/2,a))**2
    if r:e[-r:]=np.cos(np.linspace(0,np.pi/2,r))**2
    return e
def tone(f,d=.2,decay=9,kind='pluck'):
    t=np.arange(int(d*SR))/SR; x=np.zeros(len(t))
    for h in range(1,9 if kind=='pluck' else 4):
        x+=np.sin(2*np.pi*f*h*t+.03*h)*np.exp(-t*decay*(1+.3*h))/(h**1.5)
    return x*env(len(x),.003,.025)
def mix(parts,d=None):
    n=int(d*SR) if d else max(int(at*SR)+len(x) for at,x,g in parts)
    out=np.zeros(n)
    for at,x,g in parts:
        a=int(at*SR);l=min(len(x),n-a)
        if l>0:out[a:a+l]+=x[:l]*g
    return out
def noise(d,lo=900,hi=6500):
    x=RNG.standard_normal(int(SR*d));x=filt(x,hi)
    return filt(x,lo,'highpass')*env(len(x),.015,.035)
def sweep(start,end,d=.18):
    t=np.arange(int(d*SR))/SR;phase=2*np.pi*np.cumsum(np.linspace(start,end,len(t)))/SR
    return np.sin(phase)*env(len(t),.01,.05)*np.exp(-t*3)
def chime(notes,d=.65):
    return mix([(i*.105,tone(440*2**((n-69)/12),d,6),.6) for i,n in enumerate(notes)])
def original():return {'type':'original-synthesis','creator':'Created for Abu Al-Abd in this workspace','sourceUrl':None,'license':'Original project asset; no third-party recordings or samples','attributionRequired':False,'dateCreated':'2026-12-01'}
def save(id,x,category,desc,folder,volume=.65,loop=False,group=None,priority=3,source=None,art=None,cooldown=90):
    x=np.asarray(x,dtype=np.float64);x-=x.mean(axis=0)
    if loop:
        blend=np.linspace(0,1,128)
        if x.ndim==2:blend=blend[:,None]
        x[-128:]=x[-128:]*(1-blend)+x[0]*blend
    if not loop:
        mag=np.max(np.abs(x),axis=1) if x.ndim==2 else np.abs(x)
        idx=np.flatnonzero(mag>.0002)
        if len(idx):x=x[max(0,idx[0]-220):min(len(x),idx[-1]+882)]
        x*=env(len(x),.003,.02)[:,None] if x.ndim==2 else env(len(x),.003,.02)
    target={'music':-.0,'ambience':-.0}.get(category,0)
    peak=np.max(np.abs(x)); rms=np.sqrt(np.mean(x*x))
    targetRms=10**(({'music':-22,'ambience':-29,'character':-23,'ui':-24,'timer':-23}.get(category,-23))/20)
    gain=min(targetRms/max(rms,1e-9),.50/max(peak,1e-9));x*=gain
    path=AUDIO/folder/(id+'.wav');path.parent.mkdir(parents=True,exist_ok=True)
    sf.write(path,x,SR,subtype='PCM_16')
    ogg=path.with_suffix('.ogg');subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-i',str(path),'-c:a','libvorbis','-q:a','4',str(ogg)],check=True)
    info=source or original()
    entry={'id':id,'path':str(ogg.relative_to(ROOT/'public')).replace('\\','/'),'fallback':str(path.relative_to(ROOT/'public')).replace('\\','/'),'category':category,'volume':volume,'loop':loop,'variationGroup':group or id,'priority':priority,'cooldownMs':cooldown,'pitchVariation':0 if loop or category in ['music','timer'] else .015,'duration':round(len(x)/SR,4),'description':desc,'art':art or 'Assets/Characters/AbuAlAbd/idle.png','source':info}
    ENTRIES.append(entry)
    AUDIT.append({'id':id,'peakDbFS':round(20*np.log10(max(np.max(np.abs(x)),1e-10)),2),'rmsDbFS':round(20*np.log10(max(np.sqrt(np.mean(x*x)),1e-10)),2),'duration':entry['duration'],'loopSeamDelta':float(np.max(np.abs(x[0]-x[-1]))) if loop else None,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
    return id
def imported(id,pack,name,cat,desc,folder,volume=.65,art=None):
    src=next((Path('work/audio-sources')/pack).rglob(name));x,sr=sf.read(src)
    if x.ndim==2:x=x.mean(axis=1)
    if sr!=SR:x=resample_poly(x,SR//math.gcd(SR,sr),sr//math.gcd(SR,sr))
    x=filt(x,6500)
    return save(id,x,cat,desc,folder,volume,source={'type':'licensed-derivative','creator':'Kenney','originalFilename':name,'sourceUrl':'https://kenney.nl/assets/'+pack+'-sounds','license':'CC0-1.0','licenseUrl':'https://creativecommons.org/publicdomain/zero/1.0/','attributionRequired':False,'dateDownloaded':'2026-12-01','processing':'mono fold-down, gentle low-pass, silence trim, fades, RMS target and -6 dBFS peak ceiling, WAV/OGG export'},art=art)

# One consistent soft UI family; stronger cues remain within the same palette.
ui=[('ui_click','click_001.ogg','نقرة زر'),('ui_press','click_002.ogg','ضغط زر'),('ui_release','click_003.ogg','إفلات زر'),('menu_open','open_001.ogg','فتح القائمة'),('menu_close','close_001.ogg','إغلاق القائمة'),('tab_switch','switch_001.ogg','تبديل تبويب'),('ingredient_select','select_001.ogg','اختيار مكوّن'),('ingredient_deselect','back_001.ogg','إلغاء اختيار المكوّن'),('customer_select','select_002.ogg','اختيار زبون'),('order_select','select_003.ogg','اختيار طلب'),('ui_confirm','confirmation_001.ogg','تأكيد'),('ui_cancel','back_002.ogg','إلغاء'),('ui_error','error_001.ogg','خطأ أو رصيد غير كافٍ')]
for id,name,label in ui:imported(id,'interface',name,'ui',label,'sfx/ui',.42,'Assets/UI/Buttons/ingredient.png')
foley=[('cup_place','impactPlate_light_000.ogg','صحن وفنجان على الكاونتر','drinks/coffee','Assets/Food/Drinks/finjan.png'),('cup_tray','impactPlate_light_001.ogg','فنجان على الصينية','drinks/coffee','Assets/Food/Drinks/coffee_tray.png'),('tea_glass','impactGlass_light_000.ogg','كاسة شاي على الكاونتر','drinks/tea','Assets/Food/Drinks/tea_glass.png'),('dallah_handle','impactMetal_light_000.ogg','حمل الدلّة','drinks/coffee','Assets/Food/Drinks/dallah.png'),('tray_place','impactMetal_light_001.ogg','وضع صينية التقديم','food/shawarma','Assets/Food/Shawarma/serving_tray.png'),('meat_place','impactSoft_medium_000.ogg','وضع اللحم على الخبز','food/shawarma','Assets/Ingredients/chicken_meat.png')]
for id,name,label,folder,art in foley:imported(id,'impact',name,'sfx',label,'sfx/'+folder,.62,art)
for i in range(3):imported('footstep_'+str(i+1),'impact',f'footstep_wood_00{i}.ogg','sfx','خطوة على أرضية المحل','sfx/characters/customers',.45)

# Designed food gestures: crisp cuts, leafy rustle, wet pops, sauce and paper.
cuts=mix([(i*.12,noise(.07,1300,7000)+.2*tone(190,.07,28),.65) for i in range(3)])
save('shawarma_cut',cuts,'sfx','ثلاث قطعات خفيفة للشاورما','sfx/food/shawarma',art='Assets/Food/Shawarma/shawarma_knife.png')
save('vegetables_add',mix([(i*.065,noise(.09,1800,7500),.4) for i in range(4)]),'sfx','حفيف الخضار الطازجة','sfx/food/shawarma',art='Assets/Ingredients/lettuce.png')
save('pickles_add',mix([(i*.095,sweep(900,220,.065),.3) for i in range(3)]),'sfx','إضافة المخلل','sfx/food/shawarma',art='Assets/Ingredients/pickles.png')
save('sauce_add',noise(.35,150,2200)*(.6+.4*np.sin(np.arange(int(.35*SR))/SR*22)),'sfx','عصرة صلصة قصيرة','sfx/food/shawarma',art='Assets/Ingredients/garlic_sauce.png')
save('shawarma_wrap',mix([(0,noise(.28,1600,6000),.4),(.25,noise(.2,1200,5500),.5)]),'sfx','حفيف ورق تغليف الشاورما','sfx/food/shawarma',art='Assets/Food/Shawarma/wrapped_sandwich.png')
save('fries_container',mix([(i*.045,noise(.055,2100,7000),.25) for i in range(8)]),'sfx','بطاطا تدخل العبوة','sfx/food/fries',art='Assets/Ingredients/fries.png')
save('falafel_crisp',mix([(i*.09,noise(.08,700,6500),.35) for i in range(3)]),'sfx','قرمشة فلافل كرتونية','sfx/food/falafel',art='Assets/Food/Falafel/falafel.png')
def pour(d,seed,bright=1):
    rng=np.random.default_rng(seed);t=np.arange(int(d*SR))/SR
    x=noise(d,350,4400)*.16
    for at in np.arange(.04,d-.04,.055):
        a=int(at*SR);drop=sweep(rng.uniform(1100,2300)*bright,rng.uniform(300,700),.055)
        x[a:a+min(len(drop),len(x)-a)]+=drop[:min(len(drop),len(x)-a)]*.10
    return x*env(len(x),.06,.09)
save('coffee_pour',pour(.85,8,.7),'sfx','سكب القهوة بالدلة','sfx/drinks/coffee',art='Assets/Food/Drinks/dallah.png')
save('tea_pour',pour(1.05,19,1.1),'sfx','سكب الشاي في الكاسة','sfx/drinks/tea',art='Assets/Food/Drinks/tea_glass.png')
save('spoon_stir',mix([(i*.14,tone(1600+i*25,.15,18),.3) for i in range(5)]),'sfx','ملعقة تحرّك الكاسة','sfx/drinks/tea',art='Assets/Kitchen/tea_kettle.png')
save('turkish_coffee_prepare',mix([(0,noise(.7,160,2100),.22),(.1,pour(.6,33,.6),.3)]),'sfx','فقاعات تحضير القهوة التركية','sfx/drinks/coffee',art='Assets/Food/Drinks/turkish_coffee.png')
save('tea_prepare',mix([(0,noise(.7,500,3500),.18),(.45,tone(1100,.3,12),.2)]),'sfx','تحضير إبريق الشاي','sfx/drinks/tea',art='Assets/Kitchen/tea_kettle.png')
save('fries_prepare',noise(.9,650,6500),'sfx','قلي البطاطا القصير','sfx/food/fries',art='Assets/Ingredients/fries.png')

# Rewards share a D/A plucked-metal family; no casino sirens.
for id,notes,label in [('coin_collect',[86,93],'تحصيل عملات'),('reward_small',[74,81,86],'مكافأة صغيرة'),('reward_large',[74,78,81,86,93],'مكافأة كبيرة'),('upgrade_purchase',[69,74,78,81],'شراء ترقية'),('item_unlock',[74,78,86],'فتح عنصر'),('sticker_unlock',[81,86,93],'ملصق جديد'),('achievement_unlock',[74,81,86,93],'إنجاز جديد'),('day_complete',[62,69,74,78,81,86],'اكتمال اليوم'),('game_over',[69,67,63,62],'انتهاء المحاولة')]:
    save(id,chime(notes),'rewards',label,'sfx/rewards',.58,priority=6,art='Assets/Icons/coin.png',cooldown=220)
for id,notes,label in [('timer_start',[74,81],'بداية الوقت'),('timer_low',[81,74],'تنبيه وقت منخفض'),('timer_tick',[81],'آخر عشر ثوانٍ'),('timer_final',[81,86],'آخر خمس ثوانٍ'),('timer_zero',[74,69,62],'نهاية الوقت')]:
    save(id,chime(notes,.22),'timer',label,'sfx/timer',.5,priority=7,art='Assets/UI/HUD/timer_panel.png',cooldown=150)

# Nonverbal synthetic vocal-like gestures: NOT human recordings / not Arabic speech.
def vocal(f,pattern,seed):
    rng=np.random.default_rng(seed);parts=[];at=0
    patterns={'greeting':[(1,1.2,.18),(.95,1.1,.24)],'happy':[(1,1.3,.12),(1.12,1.35,.17)],'wrong':[(1.15,.8,.3)],'impatient':[(1,.94,.14),(.92,.86,.18)],'celebrate':[(1,1.3,.12),(1.12,1.4,.14),(1.3,1.1,.25)],'no_coins':[(1.15,.83,.22),(.85,.72,.2)],'upgrade':[(.95,1.15,.15),(1.1,1.38,.22)],'warning':[(1.3,1.1,.12),(1.3,1.05,.16)],'order':[(1,1.1,.18),(1.08,1.22,.19)],'angry':[(.92,.78,.22),(1,.7,.16)],'thanks':[(1.05,1.2,.18),(.98,1.03,.22)],'disappointed':[(1,.65,.4)]}
    for j,(a,b,d) in enumerate(patterns[pattern]):
        t=np.arange(int(d*SR))/SR;freq=np.linspace(f*a,f*b,len(t))*(1+.007*np.sin(t*2*np.pi*5))
        phase=2*np.pi*np.cumsum(freq)/SR;x=np.zeros(len(t))
        # Low, rounded formants avoid intelligible words or a real-person likeness.
        for h in range(1,18):
            fh=h*f;weight=(np.exp(-((fh-520)/220)**2)+.48*np.exp(-((fh-1050)/340)**2)+.15)/h
            x+=weight*np.sin(phase*h+rng.uniform(-.02,.02))
        x=filt(x,2200)*env(len(t),.035,.045)
        parts.append((at,x,1));at+=d+.065
    return mix(parts)
owner=[('greeting','greeting','idle'),('correct','happy','happy'),('wrong','wrong','surprised'),('impatient','impatient','angry'),('celebrate','celebrate','celebrating'),('no_coins','no_coins','tired'),('upgrade','upgrade','happy'),('warning','warning','surprised')]
for k,(id,pattern,pose) in enumerate(owner):
    for v in range(2):save('abu_'+id+'_'+str(v+1),vocal(138+v*4,pattern,100+k*3+v),'character','أبو العبد — '+id+' — تفاعل اصطناعي غير لفظي','sfx/characters/abu-al-abd',.58,group='abu_'+id,priority=5,art='Assets/Characters/AbuAlAbd/'+pose+'.png',cooldown=900)
customers=[('young_man',195),('middle_aged_man',158),('elderly',165),('hijab_woman',225),('student',245),('office_worker',180),('delivery_rider',205),('impatient_customer',210)]
for ci,(person,f) in enumerate(customers):
    for si,state in enumerate(['order','happy','impatient','angry','thanks','disappointed']):
        for v in range(2 if state in ['order','happy'] else 1):
            pose={'order':'waiting','thanks':'happy','disappointed':'leaving'}.get(state,state)
            save(person+'_'+state+'_'+str(v+1),vocal(f+v*3,state,200+ci*20+si*2+v),'character',person+' — '+state+' — تفاعل اصطناعي غير لفظي','sfx/characters/customers',.52,group=person+'_'+state,art='Assets/Characters/Customers/'+person+'/'+pose+'.png',cooldown=1200)

# Circular ambient beds, no intelligible chatter. Crossfade-tail splice avoids discontinuity.
def loopify(x,fade=.2):
    n=int(fade*SR);a=np.linspace(0,1,n,endpoint=False)
    if x.ndim==2:a=a[:,None]
    x=x.copy();x[:n]=x[-n:]*(1-a)+x[:n]*a
    return x[:-n]
for name,label,cut,seed in [('rotisserie','شوي هادئ ودوران السيخ',4300,13),('restaurant','جو محل خفيف بدون حوار',1200,14),('street','هواء شارع بعيد وهادئ',2000,15)]:
    rng=np.random.default_rng(seed);d=12.2;t=np.arange(int(d*SR))/SR
    x=filt(rng.standard_normal(len(t)),cut)*(.3+.04*np.sin(t*2*np.pi*.25))
    if name=='rotisserie':x=filt(x,600,'highpass')+.012*np.sin(2*np.pi*80*t)
    else:x=filt(x,180,'highpass')
    x=loopify(x)
    save('amb_'+name,x,'ambience',label,'ambience/'+('kitchen' if name=='rotisserie' else name),.15,True,art='Assets/Background/restaurant_back_wall.png',priority=1)

# Original sparse Hijaz-inspired motifs, synthetic plucked strings + soft hand percussion.
SCALE=[62,63,66,67,69,70,72,74]
MELODY=[[(0,0),(.75,2),(1.5,3),(3,2)],[(0,1),(1,0),(2.5,4)],[(0,3),(1.5,4),(2.5,5),(3.5,4)],[(0,3),(1,2),(2.5,1)],[(0,0),(1,4),(2,7),(3.25,6)],[(0,5),(1.5,4),(3,3)],[(0,2),(.75,3),(2,1),(3,0)],[(0,4),(2,0)]]
def percussion(doum=True):
    d=.18 if doum else .1;t=np.arange(int(d*SR))/SR
    x=sweep(145 if doum else 480,65 if doum else 230,d)*.6
    return x+noise(d,1400,5400)*(.05 if doum else .14)*np.exp(-t*35)
def music(kind,bpm,bars):
    beat=60/bpm;dur=bars*4*beat;n=int(dur*SR);out=np.zeros((n,2));rng=np.random.default_rng(91)
    def add(at,x,g,pan=0):
        start=int(at*SR);ix=(start+np.arange(len(x)))%n
        for ch,level in enumerate([np.sqrt((1-pan)/2),np.sqrt((1+pan)/2)]):np.add.at(out[:,ch],ix,x*g*level)
    for b in range(bars):
        root=[50,50,55,57,50,55,57,50][b%8]
        add(b*4*beat,tone(440*2**((root-69)/12),1.4,3.8),.23,-.15)
        for pos,degree in MELODY[b%8]:
            if kind=='menu' and pos==.75:continue
            midi=SCALE[degree]+(12 if kind=='results' else 0)
            note=tone(440*2**((midi-69)/12),1.1,4.8)
            add((b*4+pos)*beat,note,.20,.22)
            add((b*4+pos)*beat+.115,note,.035,-.25)
        for pos,doum in [(0,True),(1.5,False),(2,True),(3,False),(3.5,False)]:
            if kind=='shop' and pos==3.5:continue
            add((b*4+pos)*beat,percussion(doum),.18 if kind=='pressure' else .11,-.15)
        if kind=='pressure':
            for pos in [.5,1,2.5]:add((b*4+pos)*beat,percussion(False),.07,.1)
    # Periodic delay: tails wrap at the seam, no fade-to-silence at each loop boundary.
    out+=np.roll(out,int(.19*SR),axis=0)*.075
    return filt(np.concatenate([out[-4096:],out]),5200)[4096:]
for kind,bpm,bars in [('menu',92,8),('gameplay',96,16),('pressure',108,8),('results',96,4),('shop',92,8)]:
    save('music_'+kind,music(kind,bpm,bars),'music','لحن أصلي بآلات وترية وإيقاع اصطناعي مستوحى من الحجاز — '+kind,'music/'+kind,.24,True,priority=0,art='Assets/Background/restaurant_back_wall.png')

# Central event families; aliases share files rather than duplicate assets.
mapping={'BUTTON_CLICK':'ui_click','BUTTON_PRESS':'ui_press','BUTTON_RELEASE':'ui_release','MENU_OPEN':'menu_open','MENU_CLOSE':'menu_close','TAB_SWITCH':'tab_switch','INGREDIENT_SELECTED':'ingredient_select','INGREDIENT_DESELECTED':'ingredient_deselect','CUSTOMER_SELECTED':'customer_select','ORDER_SELECTED':'order_select','CONFIRM':'ui_confirm','CANCEL':'ui_cancel','INSUFFICIENT_COINS':'ui_error','UPGRADE_UNAVAILABLE':'ui_error','CUSTOMER_ARRIVED':'footstep','CUSTOMER_LEFT':'footstep','SHAWARMA_CUT':'shawarma_cut','MEAT_ADDED':'meat_place','VEGETABLES_ADDED':'vegetables_add','PICKLES_ADDED':'pickles_add','SAUCE_ADDED':'sauce_add','SHAWARMA_WRAPPED':'shawarma_wrap','TRAY_PLACED':'tray_place','SHAWARMA_SERVED':'tray_place','SHAWARMA_PREPARED':'ui_confirm','FRIES_PREPARED':'fries_prepare','FRIES_PACKED':'fries_container','FALAFEL_PREPARED':'falafel_crisp','DALLAH_HANDLED':'dallah_handle','COFFEE_POURED':'coffee_pour','CUP_PLACED':'cup_place','CUP_ON_TRAY':'cup_tray','TURKISH_COFFEE_PREPARED':'turkish_coffee_prepare','TEA_PREPARED':'tea_prepare','TEA_POURED':'tea_pour','TEA_GLASS_PLACED':'tea_glass','SPOON_STIRRED':'spoon_stir','COFFEE_SERVED':'cup_tray','TEA_SERVED':'tea_glass','COFFEE_PREPARED':'ui_confirm','ORDER_COMPLETED':'reward_small','COINS_EARNED':'coin_collect','REWARD_SMALL':'reward_small','REWARD_LARGE':'reward_large','DAILY_REWARD':'reward_large','UPGRADE_PURCHASED':'upgrade_purchase','ITEM_UNLOCKED':'item_unlock','STICKER_UNLOCKED':'sticker_unlock','ACHIEVEMENT_UNLOCKED':'achievement_unlock','TIMER_START':'timer_start','TIMER_WARNING':'timer_low','TIMER_TICK':'timer_tick','TIMER_FINAL':'timer_final','TIMER_ZERO':'timer_zero','DAY_COMPLETED':'day_complete','GAME_OVER':'game_over'}
for e,s in mapping.items():EVENTS[e]=['footstep_1','footstep_2','footstep_3'] if s=='footstep' else [s]
for k,_,_ in owner:EVENTS['ABU_'+k.upper()]=[e['id'] for e in ENTRIES if e['variationGroup']=='abu_'+k]
manifest={'version':1,'sampleRate':SR,'created':'2026-12-01','defaults':{'master':.8,'music':.24,'ambience':.15,'sfx':.7,'ui':.42,'character':.55,'timer':.5,'rewards':.58},'sounds':ENTRIES,'events':EVENTS,'customerTypes':[x[0] for x in customers]}
(AUDIO/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
(ROOT/'preview/manifest.js').write_text('window.AUDIO_MANIFEST='+json.dumps(manifest,ensure_ascii=False)+';',encoding='utf-8')
(ROOT/'design/audio-audit.json').write_text(json.dumps(AUDIT,indent=2),encoding='utf-8')
for pack in ['interface','impact']:
    licensePath=next((Path('work/audio-sources')/pack).rglob('License.txt'));dest=AUDIO/'licenses'/('kenney-'+pack+'.txt');dest.parent.mkdir(exist_ok=True);shutil.copy2(licensePath,dest)
lines=['# Abu Al-Abd audio credits','', 'Downloaded 2026-12-01. Licensed source pages and included license files were checked before use.','', 'Kenney: CC0-1.0; commercial use allowed; attribution optional. Included modified excerpts are documented per file below.','', 'Original-synthesis entries were created specifically for this project with mathematical synthesis; no sampled speech, existing music or real-person voice was used. They are NOT recordings of authentic instruments or Arabic voice acting. No third-party sample attribution applies.','', '| Output (WAV and OGG) | Description | Creator / source | License | Credit required | Date |','|---|---|---|---|---|---|']
for e in ENTRIES:
    s=e['source'];src=s['sourceUrl'] or 'Original mathematical synthesis (tools/build_game_audio.py)';lines.append(f"| {e['fallback']} | {e['description']} | {s['creator']} — {src} | {s['license']} | No | 2026-12-01 |")
(AUDIO/'AUDIO_CREDITS.md').write_text('\n'.join(lines),encoding='utf-8')
# Copy just the associated visual references for an offline, standalone sound catalogue.
for rel in {e['art'] for e in ENTRIES}|{'Preview/landscape_gameplay.png'}:
    src=ART/rel;dest=ROOT/'preview/art'/rel;dest.parent.mkdir(parents=True,exist_ok=True)
    if src.exists():shutil.copy2(src,dest)
print(json.dumps({'sounds':len(ENTRIES),'events':len(EVENTS),'licensed':sum(e['source']['type']=='licensed-derivative' for e in ENTRIES),'music':5,'ambience':3,'maxPeak':max(a['peakDbFS'] for a in AUDIT)},indent=2))
