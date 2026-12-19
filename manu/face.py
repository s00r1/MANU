"""Smooth OLED animation and a PCM-derived, time-indexed voice envelope."""
import math, random, threading, time, sys
from array import array
from collections import deque

class Envelope:
    def __init__(self):self.queue=deque();self.end=0.;self.lock=threading.Lock()
    def push(self,pcm,rate=24000,now=None):
        now=time.monotonic() if now is None else now
        a=array('h');a.frombytes(pcm[:len(pcm)//2*2])
        if sys.byteorder!='little':a.byteswap()
        step=max(1,rate//50)
        with self.lock:
            if not self.queue or self.end<now-.08:self.queue.clear();self.end=now+.06
            for i in range(0,len(a),step):
                x=a[i:i+step];rms=math.sqrt(sum(v*v for v in x)/max(1,len(x)))/32768
                self.queue.append((self.end,min(1.,rms*4.5)));self.end+=len(x)/rate
            # Preserve the earliest, about-to-play frames; cap future buffering at 65 s.
            while len(self.queue)>3250:self.queue.pop()
    def sample(self,now=None):
        now=time.monotonic() if now is None else now
        with self.lock:
            while len(self.queue)>1 and self.queue[1][0]<=now:self.queue.popleft()
            return self.queue[0][1] if self.queue and self.queue[0][0]<=now<=self.end+.04 else 0.
    def clear(self):
        with self.lock:self.queue.clear();self.end=0.

class Face:
    def __init__(self,rng=None):
        self.pupil_x=self.pupil_y=0.
        self.aperture=5.5
        self.rng=rng or random.Random();self.shift=self.x=self.y=0.;self.tx=self.ty=0.;self.nextlook=0.;self.nextblink=0.;self.blink_at=-10.;self.second_blink=False;self.h=28.;self.w=31.;self.energy=0.;self.last=None;self.bars=deque(maxlen=23)
    def update(self,now,mode,emotion='normal',level=0,expressiveness=80,speed=100,blink_rate=100):
        delta=.04 if self.last is None else min(.2,max(.005,now-self.last));self.last=now
        speed=max(.4,min(2.,speed/100));express=max(0,min(1,expressiveness/100));rate=max(.25,blink_rate/100)
        if now>=self.nextlook:
            self.tx=self.rng.choice([-11,-7,0,0,0,7,11])*express;self.ty=self.rng.choice([-5,0,0,4])*express
            self.nextlook=now+self.rng.uniform(1.7,5.5)/speed
        if now>=self.nextblink:
            self.blink_at=now;self.nextblink=now+(self.rng.uniform(2.4,6.8)/rate if self.second_blink or self.rng.random()>.17 else .32)
            self.second_blink=self.nextblink-now<.4
        alpha=1-math.exp(-delta*11*speed);self.energy+=(max(0,min(1,level))-self.energy)*(1-math.exp(-delta*19))
        tx,ty=self.tx,self.ty
        if mode=='listen':tx,ty=tx*.15,ty*.1
        if mode=='think':tx,ty=8*express,-6*express
        if mode in ('sleep','muted'):tx=ty=0
        self.x+=(tx-self.x)*alpha;self.y+=(ty-self.y)*alpha
        h={'idle':31,'listen':40,'talk':33,'think':25,'sleep':5,'muted':5,'error':12,'music':26,'alarm':45}.get(mode,31)
        w=31.; tilt=0.
        if mode=='talk':h+=self.energy*12*express;w+=self.energy*3*express
        if mode=='listen':h+=math.sin(now*3.1)*1.5*express
        if mode=='sleep':h+=math.sin(now*1.1)*1.5*express
        if mode=='music':h+=math.sin(now*6)*4*express
        if mode=='alarm':h+=math.sin(now*9)*7*express
        if mode not in ('sleep','muted','error'):
            h+=math.sin(now*1.6)*1.6*express
            if emotion=='surprise':h+=12*express;w+=3*express
            if emotion=='soft':h-=10*express;w+=3*express
            if emotion=='sad':h-=7*express;tilt=6*express
            if emotion=='angry':h-=4*express;tilt=-8*express
        self.h+=(h-self.h)*alpha;self.w+=(w-self.w)*alpha
        duration=.20/speed;phase=(now-self.blink_at)/duration
        b=1 if not 0<=phase<=1 or mode in ('sleep','muted') else .09+.91*abs(2*phase-1)**1.5
        hh=max(3,self.h*b);wink=emotion=='wink' and mode not in ('sleep','muted')
        if mode=='talk':
            self.bars.append(min(1.,math.sqrt(max(0.,level))*1.45))
        else:
            self.bars.clear()
        shift=-6 if mode=='talk' else 5 if mode=='think' else 0
        if mode=='talk':
            hh=min(hh,36)
        self.shift+=(shift-self.shift)*alpha
        # Follow the gaze, not the layout shifts for brows and the waveform.
        follow=1-math.exp(-delta*16*speed)
        self.pupil_x+=(self.x*.58-self.pupil_x)*follow
        self.pupil_y+=(self.y*.82-self.pupil_y)*follow
        # The iris moves more slowly than the lids. A blink only clips the pupil.
        target=max(3.5,min(8.5,5.6+(self.h-31)*.17))
        self.aperture+=(target-self.aperture)*(1-math.exp(-delta*6))
        return {'pupil_x':self.pupil_x,'pupil_y':self.pupil_y,'radius':self.aperture,
                'thinking':mode=='think','brow':round(2*math.sin(now*4)),
                'levels':tuple(self.bars),'x':self.x,'y':self.y+self.shift,'width':max(20,self.w),'left_h':max(3,hh*(.12 if wink else 1)), 'right_h':hh,'tilt':tilt,'smile':emotion in ('happy','laugh') and mode not in ('sleep','muted') and b>.55,'energy':self.energy}

def pupil_box(f,x,y,w,h):
    if h<11:return None
    r=min(round(f.get('radius',6)),int((w-6)/2),int((h-6)/2))
    if r<2:return None
    dx=f.get('pupil_x',0.)
    dy=f.get('pupil_y',0.)
    # Constrain the centre to an ellipse inset from the curved lids.
    rx=max(0,w/2-r-2.5)
    ry=max(0,h/2-r-2.5)
    if not rx:dx=0
    if not ry:dy=0
    scale=max(1.,math.hypot(dx/(rx or 1),dy/(ry or 1)))
    px,py=round(x+dx/scale),round(y+dy/scale)
    return (px-r,py-r,px+r,py+r)


def draw_face(draw,f,style='rounded'):
    for i,cx in enumerate((40,88)):
        h=f['left_h'] if i==0 else f['right_h'];w=f['width'];x=cx+f['x'];y=32+f['y'];
        x0,y0,x1,y1=map(round,(x-w/2,y-h/2,x+w/2,y+h/2))
        if f.get('thinking'):
            inner=1 if i==0 else -1
            base=max(5,min(14,y0-7))+inner*f['brow']
            draw.line((round(x)-inner*12,base-2,round(x)+inner*12,base+2),fill=255,width=3)
        if f['smile']:
            draw.arc((x0,y0,x1,y1+12),180,360,fill=255,width=5);continue
        rad=min(max(1,round(h/2)),9 if style=='rounded' else 3 if style=='square' else 17)
        draw.rounded_rectangle((x0,y0,x1,y1),radius=rad,fill=255)
        box=pupil_box(f,x,y,w,h)
        if box:draw.ellipse(box,fill=0)
        t=round(f['tilt']*(1 if i==0 else -1))
        if t and h>12:
            if t>0:draw.polygon([(x0,y0),(x1,y0),(x1,y0+t)],fill=0)
            else:draw.polygon([(x0,y0),(x1,y0),(x0,y0-t)],fill=0)

    # 23 recent RMS measurements, newest on the right, no synthetic movement.
    for i,level in enumerate(reversed(f.get('levels',()))):
        x=107-4*i
        amplitude=round(5*level)
        draw.rectangle((x,57-amplitude,x+1,57+amplitude),fill=255)

EXPRESSIONS=['normal','happy','laugh','soft','surprise','sad','angry','wink']
FACE_TOOL={'name':'manu_expression','description':'Anime les yeux de MANU pour sourire, rire, faire un clin d’œil, paraître surpris, doux ou jouer un personnage. Ne pas annoncer une action non confirmée.','parameters':{'type':'OBJECT','properties':{'expression':{'type':'STRING','enum':EXPRESSIONS}},'required':['expression']}}
def expression(state,value):
    if value not in EXPRESSIONS:return {'ok':False,'message':'Expression inconnue.'}
    state['expression_override']=value;state['expression_until']=time.monotonic()+2.8
    return {'ok':True,'message':'Expression affichée.'}
