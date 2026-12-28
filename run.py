"""Autonomous vertical 3D country ranking renderer. See README for data limits."""
import os,sys,subprocess,shutil,venv,json,math,wave
from pathlib import Path
ROOT=Path(__file__).resolve().parent
L=json.loads((ROOT/'data/labels_en.json').read_text(encoding='utf-8'))
DURATION_SEC=72
FPS=30
VENV_DIR=ROOT/'.venv_divorce_race'
TEMP_DIR=ROOT/'.temp_divorce_assets'

def bootstrap():
    try:
        venv.create(VENV_DIR,with_pip=True)
        py=VENV_DIR/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
        subprocess.check_call([str(py),'-m','pip','install','numpy','pandas','matplotlib','requests','pillow','imageio-ffmpeg','-q'])
        subprocess.check_call([str(py),str(__file__),'--worker'])
    finally:
        shutil.rmtree(VENV_DIR,ignore_errors=True)
        shutil.rmtree(TEMP_DIR,ignore_errors=True)

def worker(preview=False):
    import numpy as np
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    TEMP_DIR.mkdir(exist_ok=True)
    out=ROOT/'previews';out.mkdir(exist_ok=True)
    series=json.loads((ROOT/'data/series.json').read_text(encoding='utf-8'))
    W,H=1080,1920
    fontpaths=[ROOT/'fonts/DejaVuSans.ttf',Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')]
    regular=next(p for p in fontpaths if p.exists())
    bold=regular.with_name('DejaVuSans-Bold.ttf')
    fonts={}
    def font(size,b=False):
        key=(size,b)
        if key not in fonts:fonts[key]=ImageFont.truetype(str(bold if b else regular),size)
        return fonts[key]
    def txt(d,xy,s,size=25,color='#e2e8e5',b=False,anchor=None):
        d.text(xy,s,font=font(size,b),fill=color,anchor=anchor)
    def label(s):return s
    green=(148,238,177)
    n=DURATION_SEC*FPS
    ts=np.arange(n)/FPS
    years=1948+np.clip((ts-2)/65,0,1)*(2026+8/12-1948)
    values=np.zeros((n,len(series)))
    for j,s in enumerate(series):
        values[:,j]=np.interp(years,s['years'],s['values'],left=0)
        values[years<s['years'][0],j]=0
        # Do not imply a measured trend across long gaps or coverage breaks.
        for a,b,va,vb in zip(s['years'][:-1],s['years'][1:],s['values'][:-1],s['values'][1:]):
            if b-a>3 or (s['code']=='US' and b==2000) or (s['code']=='CN' and b==2024):
                mask=(years>=a)&(years<b)
                u=np.clip((years[mask]-(b-.5))/.5,0,1)
                u=u*u*(3-2*u)
                values[mask,j]=va+(vb-va)*u
    ranks=np.argsort(np.argsort(-values,axis=1,kind='stable'),axis=1,kind='stable').astype(float)
    ranks[values==0]=20
    window=np.hanning(35);window/=window.sum()
    for j in range(len(series)):
        ranks[:,j]=np.convolve(np.pad(ranks[:,j],(17,17),mode='edge'),window,mode='valid')
    maxima=values.max(axis=1)*1.03
    # A procedural soft emerald vignette keeps chart contrast stable.
    yy,xx=np.mgrid[0:H,0:W];glow=np.exp(-((xx-830)**2/(750**2)+(yy-600)**2/(1050**2)))
    arr=np.zeros((H,W,3),dtype=np.uint8)
    for c,(base,amp) in enumerate([(9,5),(14,14),(17,9)]):arr[:,:,c]=base+amp*glow
    bg=Image.fromarray(arr)
    bd=ImageDraw.Draw(bg)
    for x in range(0,W,90):bd.line((x,0,x,H),fill=(18,28,29))
    for y in range(0,H,90):bd.line((0,y,W,y),fill=(18,28,29))
    bd.rounded_rectangle((36,54,1044,299),radius=38,fill='#151e22',outline='#33483e',width=2)
    txt(bd,(66,78),'1948  /  09.2026',24,'#98b0a5',True)
    txt(bd,(62,113),label(L['text_0']),76,b=True)
    txt(bd,(66,205),label(L['text_1']),43,'#a9e9ba',True)
    txt(bd,(48,339),label(L['text_2']),32,b=True)
    txt(bd,(48,391),label(L['text_3']),21,'#92a89f',True)
    txt(bd,(1032,391),label(L['text_4']),19,'#92a89f',anchor='ra')
    bd.line((46,434,1034,434),fill='#31413b',width=2)
    # Flags are identifiers using current designs, not historical territorial claims.
    def flag(code):
        asset=ROOT/'flags'/f'{code}.png'
        if asset.exists():
            actual=Image.open(asset).convert('RGBA')
            actual.thumbnail((60,40),Image.Resampling.LANCZOS)
            mask=Image.new('L',actual.size)
            ImageDraw.Draw(mask).rounded_rectangle((0,0,actual.width-1,actual.height-1),radius=3,fill=255)
            actual.putalpha(mask)
            canvas=Image.new('RGBA',(60,40))
            canvas.alpha_composite(actual,((60-actual.width)//2,(40-actual.height)//2))
            return canvas
        im=Image.new('RGB',(120,80),'white');d=ImageDraw.Draw(im)
        bands={'RU':['white','#1649a0','#d32b36'],'NL':['#ae1c28','white','#21468b'],'DE':['#171717','#d12c30','#f6cb3c'],'EG':['#ce2535','white','#161616'],'PL':['white','#db2441'],'ES':['#aa151b','#f1bf00','#aa151b']}
        if code in bands:
            cols=bands[code]
            for z,c in enumerate(cols):d.rectangle((0,z*80/len(cols),120,(z+1)*80/len(cols)),fill=c)
            if code=='EG':d.ellipse((56,33,64,49),fill='#b59436')
        elif code in ['FR','IT','MX']:
            cs={'FR':['#203a8c','white','#e13742'],'IT':['#009246','white','#ce2b37'],'MX':['#006847','white','#ce1126']}[code]
            for z,c in enumerate(cs):d.rectangle((z*40,0,z*40+40,80),fill=c)
            if code=='MX':d.ellipse((54,32,66,48),fill='#856e32')
        elif code=='JP':d.ellipse((39,19,81,61),fill='#bf1937')
        elif code=='CN':
            d.rectangle((0,0,120,80),fill='#de2910')
            def star(cx,cy,r):d.polygon([(cx+(r if k%2==0 else r*.4)*math.sin(k*math.pi/5),cy-(r if k%2==0 else r*.4)*math.cos(k*math.pi/5)) for k in range(10)],fill='#ffde00')
            star(24,24,12)
            for pos in [(43,10),(51,20),(51,33),(42,43)]:star(*pos,4)
        elif code=='SE':
            d.rectangle((0,0,120,80),fill='#006aa7');d.rectangle((35,0,49,80),fill='#fecc00');d.rectangle((0,33,120,47),fill='#fecc00')
        elif code=='TR':
            d.rectangle((0,0,120,80),fill='#e30a17');d.ellipse((23,17,70,64),fill='white');d.ellipse((34,14,75,59),fill='#e30a17');d.regular_polygon((78,38,10),5,fill='white')
        elif code=='CA':
            d.rectangle((0,0,28,80),fill='#df1434');d.rectangle((92,0,120,80),fill='#df1434')
            d.polygon([(60,15),(65,31),(77,24),(73,39),(86,43),(65,55),(63,69),(58,69),(56,55),(35,43),(48,39),(44,24),(55,31)],fill='#df1434')
        elif code in ['US','GB','AU']:
            if code=='US':
                for z in range(13):d.rectangle((0,z*80/13,120,(z+1)*80/13),fill='#b22234' if z%2==0 else 'white')
                d.rectangle((0,0,49,43),fill='#243766')
                for y in range(5,41,7):
                    for x in range(5,47,8):d.ellipse((x,y,x+2,y+2),fill='white')
            else:
                d.rectangle((0,0,120,80),fill='#172d65')
                lim=(0,0,120,80) if code=='GB' else (0,0,60,40)
                a,b,c,e=lim
                d.line((a,b,c,e),fill='white',width=14 if code=='GB' else 7);d.line((a,e,c,b),fill='white',width=14 if code=='GB' else 7)
                d.line((a,b,c,e),fill='#c62c3b',width=5 if code=='GB' else 3);d.line((a,e,c,b),fill='#c62c3b',width=5 if code=='GB' else 3)
                d.rectangle((a,(b+e)/2-9,c,(b+e)/2+9),fill='white');d.rectangle(((a+c)/2-10,b,(a+c)/2+10,e),fill='white')
                d.rectangle((a,(b+e)/2-5,c,(b+e)/2+5),fill='#c62c3b');d.rectangle(((a+c)/2-5,b,(a+c)/2+5,e),fill='#c62c3b')
                if code=='AU':
                    for x,y in [(88,20),(100,45),(81,62),(64,48)]:d.regular_polygon((x,y,5),7,fill='white')
        elif code=='KR':
            d.ellipse((41,20,79,59),fill='#cd2e3a');d.pieslice((41,20,79,59),0,180,fill='#0047a0')
            for x,y in [(20,15),(91,15),(20,59),(91,59)]:
                for z in range(3):d.line((x,y+z*4,x+12,y+z*4),fill='#161616',width=2)
        mask=Image.new('L',im.size);ImageDraw.Draw(mask).rounded_rectangle((0,0,119,79),radius=9,fill=255)
        im.putalpha(mask);return im.resize((60,40),Image.Resampling.LANCZOS)
    flags={s['code']:flag(s['code']) for s in series}
    textures={}
    def bar(w,phase,rank):
        h=51;w=max(8,int(w));key=(w,int(phase*8)%8)
        # Light-gray body with an emerald tip and cylindrical lighting.
        x=np.linspace(0,1,w)[None,:,None];y=np.linspace(0,1,h)[:,None,None]
        mix=x**1.7
        rgb=(1-mix)*np.array([199,209,207])+mix*np.array([101,213,145])
        shade=.65+.34*np.sin(np.pi*y)+.12*np.exp(-((y-.25)/.10)**2)
        rgb=np.clip(rgb*shade+10*np.exp(-((x-(phase%1))/.16)**2),0,255)
        bi=Image.fromarray(rgb.astype('uint8'))
        mask=Image.new('L',(w,h));ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),radius=min(15,w//2),fill=255)
        bi.putalpha(mask);return bi
    def frame(i):
        im=bg.copy();d=ImageDraw.Draw(im);yr=float(years[i]);vals=values[i];mx=maxima[i]
        p=(yr-1948)/(2026+8/12-1948)
        d.rounded_rectangle((64,279,1016,284),radius=2,fill='#33413a');d.rounded_rectangle((64,279,64+max(2,p*952),284),radius=2,fill=green)
        for tick in range(1,5):
            x=412+tick*116;d.line((x,449,x,1602),fill='#21302c',width=1)
        for j in np.argsort(-ranks[i]):
            rank=ranks[i,j]
            if rank>11.8 or vals[j]<=0:continue
            s=series[j];y=int(475+rank*94)
            alpha=min(1,max(0,(yr-s['years'][0])/.35)) if s['years'][0]>1948 else 1
            if alpha<=0:continue
            row=Image.new('RGBA',(W,90));rd=ImageDraw.Draw(row)
            rk=int(np.argsort(-vals,kind='stable').tolist().index(j))+1
            rd.rounded_rectangle((41,12,88,53),radius=10,fill='#1a2a24',outline='#36513f')
            txt(rd,(64,32),f'{rk:02d}',22,'#ade9be',True,'mm')
            name=s['name'];size=25
            while font(size,True).getlength(name)>207:size-=1
            txt(rd,(302,9),name,size,b=True,anchor='ra')
            last=int(s['years'][min(len(s['years'])-1,max(0,int(np.searchsorted(s['years'],yr,side='right'))-1))])
            nxt=int(np.searchsorted(s['years'],yr,side='right'))
            gap_hold=False
            if 0<nxt<len(s['years']):
                a,b=s['years'][nxt-1:nxt+1]
                gap_hold=(b-a>3 or (s['code']=='US' and b==2000) or (s['code']=='CN' and b==2024)) and yr<b-.5
            interp=yr<s['years'][-1] and not gap_hold and min(abs(yr-y) for y in s['years'])>1e-6
            stamp=(str(last)+L['text_5']) if yr>=s['years'][-1]+1 or gap_hold else (str(int(yr))+' ~' if interp else str(last))
            txt(rd,(302,43),stamp,18,'#94aaa0',anchor='ra')
            row.alpha_composite(flags[s['code']],(322,13))
            width=vals[j]/mx*470
            rd.rounded_rectangle((416,20,416+max(8,int(width)),68),radius=13,fill='#050b08')
            bi=bar(width,i/FPS*.15,j);row.alpha_composite(bi,(412,10))
            rd=ImageDraw.Draw(row)
            label=f'{int(round(vals[j])):,}'.replace(',',' ')
            if interp:label='~'+label
            txt(rd,(430+int(width),34),label,25,'#e6f1e9',True,'lm')
            if alpha<1:row.putalpha(row.getchannel('A').point(lambda a:int(a*alpha)))
            im.paste(row,(0,y),row)
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((40,1640,1040,1880),radius=30,fill='#15201d',outline='#344b3d',width=2)
        txt(d,(66,1657),str(min(2026,int(yr))),100,'#b3edc2',True)
        txt(d,(390,1678),L['text_6'] if yr>=2026.66 else L['text_7'],23,'#a8bdb2',True)
        txt(d,(390,1715),L['text_8'] if yr>=2026 else L['text_9'],24)
        txt(d,(66,1780),L['text_10'],22,'#a5b8ad')
        txt(d,(66,1817),L['text_11'],20,'#a5b8ad')
        txt(d,(66,1848),(L['coverage_us'] if 1999<=yr<=2002 else L['coverage_cn'] if 2023<=yr<=2026.7 else L['text_12']),20,'#a5b8ad')
        txt(d,(48,1893),L['text_13'],16,'#668475',True)
        txt(d,(1032,1893),'1948 - 09.2026',16,'#668475',anchor='ra')
        return im
    for year in [1948,1980,2000,2026]:
        idx=min(n-1,int(np.searchsorted(years,(2026+8/12 if year==2026 else year))))
        frame(idx).save(out/f'preview_{year}.png')
    if preview:return
    ff=shutil.which('ffmpeg')
    if not ff:
        import imageio_ffmpeg
        ff=imageio_ffmpeg.get_ffmpeg_exe()
    # Original procedural ambient-electronic score, no external samples.
    sr=44100;t=np.arange(DURATION_SEC*sr)/sr
    music=np.zeros((len(t),2),dtype=np.float64)
    chords=[[45,52,57,60],[41,48,53,57],[48,55,60,64],[43,50,55,59]]
    beat=60/108
    for start in np.arange(0,DURATION_SEC,beat):
        idx=int(start*sr);dur=min(int(beat*2.5*sr),len(t)-idx)
        tt=np.arange(dur)/sr;ch=chords[int(start/(beat*8))%4]
        note=ch[int(start/beat)%4]+12;hz=440*2**((note-69)/12)
        sig=(np.sin(2*np.pi*hz*tt)+.3*np.sin(2*np.pi*2*hz*tt))*np.exp(-tt*5)*.11
        pan=.5+.30*np.sin(start*.9)
        music[idx:idx+dur,0]+=sig*(1-pan);music[idx:idx+dur,1]+=sig*pan
        kick=.12*np.sin(2*np.pi*(52*tt+8*(1-np.exp(-20*tt))))*np.exp(-tt*18)
        music[idx:idx+dur]+=kick[:,None]
    for c in range(2):
        for block in range(math.ceil(DURATION_SEC/(beat*8))):
            a=int(block*beat*8*sr);b=min(len(t),int((block+1)*beat*8*sr));tt=t[a:b]-t[a]
            env=np.minimum(tt/.5,1)*np.minimum((len(tt)/sr-tt)/.6,1)
            for note in chords[block%4]:
                hz=440*2**((note-69)/12)*(1+(.001 if c else -.001))
                music[a:b,c]+=.028*np.sin(2*np.pi*hz*tt)*env
    fade=np.minimum(t/2,1)*np.minimum((DURATION_SEC-t)/3,1)
    music=np.clip(music*fade[:,None]*1.6,-.95,.95)
    audio=TEMP_DIR/'score.wav'
    with wave.open(str(audio),'wb') as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(sr);f.writeframes((music*32767).astype('<i2').tobytes())
    silent=TEMP_DIR/'silent.mp4'
    cmd=[ff,'-y','-loglevel','error','-f','rawvideo','-vcodec','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p',str(silent)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(n):
        proc.stdin.write(frame(i).tobytes())
        if i%150==0:print(f'Rendered {i}/{n} frames',flush=True)
    proc.stdin.close()
    if proc.wait()!=0:raise RuntimeError('FFmpeg render failed')
    subprocess.check_call([ff,'-y','-loglevel','error','-i',str(silent),'-i',str(audio),'-c:v','copy','-c:a','aac','-b:a','192k','-t',str(DURATION_SEC),'-movflags','+faststart',str(ROOT/'divorces_1948_2026.mp4')])
    shutil.rmtree(TEMP_DIR,ignore_errors=True)
    print('Video complete.',flush=True)

if __name__=='__main__':
    if '--worker' in sys.argv or '--preview' in sys.argv:worker('--preview' in sys.argv)
    else:bootstrap()
