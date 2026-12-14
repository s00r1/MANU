import time, random, math, threading, logging, pathlib
log=logging.getLogger('manu')
def eyes(state,c):
    try:
        from PIL import Image,ImageDraw
        from luma.core.interface.serial import i2c
        from luma.oled.device import ssd1306,sh1106
        device={'ssd1306':ssd1306,'sh1106':sh1106}[c['oled_driver']](i2c(port=c['oled_bus'],address=c['oled_address']),width=128,height=64)
    except Exception:log.warning('OLED indisponible : vérifier bus et pilote');return
    blink=time.monotonic()+3; look=0; target=0; nextlook=0
    while True:
        try:
            now=time.monotonic(); mode=state.get('face','idle'); im=Image.new('1',(128,64)); d=ImageDraw.Draw(im)
            if mode=='setup':
                d.text((0,0),'MANU / CONFIG',fill=255); d.text((0,16),'WiFi: MANU-SETUP',fill=255); d.text((0,30),'Code: '+state.get('password',''),fill=255); d.text((0,46),'192.168.77.1',fill=255)
            elif mode=='enroll':
                d.text((0,0),'MANU / VOIX',fill=255);d.text((0,18),'Parle 3 fois, 5 sec',fill=255);d.text((0,38),state.get('message','Enregistrement')[:21],fill=255)
            else:
                if now>nextlook:target=random.choice([-9,0,0,8]);nextlook=now+random.uniform(2,5)
                look+=(target-look)*.22
                if now>blink+.25:blink=now+random.uniform(2.5,6)
                b=max(.09,abs(now-blink-.12)/.12) if blink<=now<=blink+.24 else 1
                h={'idle':28,'listen':40,'talk':33,'think':25,'error':12,'muted':5,'sleep':5,'music':19}.get(mode,32)
                if mode in ('talk','music'):h+=4*math.sin(now*9)
                emotion=state.get('emotion','normal') if mode=='talk' else 'normal'
                if emotion=='surprise':h+=12
                if emotion=='soft':h-=8
                h=max(3,int(h*b)); y=(64-h)//2
                for x in (24,72):
                    xx=int(x+look)
                    if mode=='music' or (emotion=='happy' and b>.5):d.arc((xx,y,xx+31,y+h+10),180,360,fill=255,width=5)
                    else:d.rounded_rectangle((xx,y,xx+31,y+h),radius=min(9,h//2),fill=255)
            device.display(im); time.sleep(.055)
        except Exception:log.warning('Erreur affichage OLED');time.sleep(2)

def buttons(pins,callback,active_low=False):
    # Modern Armbian kernels use the character-device GPIO interface.
    try:
        import gpiod
        from gpiod.line import Direction, Bias, Value
        for path in sorted(pathlib.Path('/dev').glob('gpiochip*')):
            with gpiod.Chip(str(path)) as chip:
                info=chip.get_info()
                if 'pinctrl' not in info.label and 'pio' not in info.label:continue
                if info.num_lines < 32:continue
                try:
                    if chip.get_line_info(0).name not in ('PA0',None,''):continue
                except OSError:continue
                settings=gpiod.LineSettings(direction=Direction.INPUT,bias=Bias.PULL_UP if active_low else Bias.PULL_DOWN,active_low=active_low)
                with chip.request_lines(config={tuple(pins):settings},consumer='MANU NanoHat') as req:
                    old=req.get_values(pins);last=[0.0]*len(pins)
                    while True:
                        values=req.get_values(pins);now=time.monotonic()
                        for i,v in enumerate(values):
                            if v==Value.ACTIVE and old[i]!=Value.ACTIVE and now-last[i]>.4:callback(i+1);last[i]=now
                        old=values;time.sleep(.035)
        log.warning('Aucun contrôleur GPIO principal trouvé')
    except (ImportError,AttributeError,OSError,ValueError) as exc:
        log.warning('libgpiod indisponible : %s ; essai sysfs',type(exc).__name__)
    buttons_sysfs(pins,callback,active_low)

def buttons_sysfs(pins,callback,active_low=False):
    root=pathlib.Path('/sys/class/gpio'); paths={}
    for i,pin in enumerate(pins):
        p=root/f'gpio{pin}'
        try:
            if not p.exists():(root/'export').write_text(str(pin));time.sleep(.15)
            (p/'direction').write_text('in');paths[i+1]=p/'value'
        except OSError:log.warning('GPIO %s indisponible',pin)
    old={};last={i:0 for i in paths}
    for i,p in paths.items():
        try:old[i]=int(p.read_text().strip()) ^ int(active_low)
        except OSError:old[i]=0
    while True:
        for i,p in paths.items():
            try:
                v=int(p.read_text().strip()) ^ int(active_low);now=time.monotonic()
                if v and not old[i] and now-last[i]>.4:callback(i);last[i]=now
                old[i]=v
            except OSError:pass
        time.sleep(.035)
