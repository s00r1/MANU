import time, random, math, threading, logging, pathlib
from .face import Face, draw_face
log=logging.getLogger('manu')
def setup_qr(password=None):
    """Encode the running access point only. No home network data."""
    auth='nopass' if password is None else 'WPA'
    return qr_matrix(f"WIFI:S:MANU-SETUP;T:{auth};P:{password or ''};H:false;;")


def qr_matrix(payload):
    import qrcode
    qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L,border=0)
    qr.add_data(payload,optimize=0)
    qr.make(fit=True)
    return tuple(tuple(row) for row in qr.get_matrix())


def draw_setup(d,matrix):
    # OLED 128x64. Keep pixels square, with a bright quiet zone on all sides.
    size=len(matrix)
    scale=2 if size<=29 else 1
    x0=(128-size*scale)//2
    y0=(64-size*scale)//2
    d.rectangle((x0-8,0,127-x0+8,63),fill=255)
    for y,row in enumerate(matrix):
        for x,dark in enumerate(row):
            if dark:
                px=x0+x*scale
                py=y0+y*scale
                d.rectangle((px,py,px+scale-1,py+scale-1),fill=0)


def render_eyes(d,face,state,settings,now,mode,preview=False):
    matrix=state.get('wifi_qr')
    if matrix:
        draw_setup(d,matrix)
        return
    if preview or mode=='setup' or (mode in ('sleep','error') and settings.get('awake_eyes',False)):
        mode='idle'
    elif mode=='enroll':
        mode='listen'
    if state.get('alarm_active') and not preview and not state.get('scenario_active'):
        mode='alarm'
    emotion=state.get('emotion','normal') if mode=='talk' else 'normal'
    if state.get('expression_until',0)>now:emotion=state.get('expression_override','normal')
    if preview:emotion=state.get('face_preview_emotion','normal')
    envelope=state.get('voice_envelope');level=envelope.sample(now) if envelope else 0.
    frame=face.update(now,mode,emotion,level,settings.get('eye_expressiveness',80),settings.get('eye_speed',100),settings.get('eye_blink',100))
    if state.get('face')=='sleep' and mode=='idle' and not preview:
        for key in ('left_h','right_h'):
            frame[key]=min(frame[key],23 if not state.get('expression_override') or now>=state.get('expression_until',0) else 44)
    listening=mode=='listen' and not state.get('muted') and not state.get('alarm_audio')
    if listening:
        # Keep two clear rows above the indicator even during a downward glance.
        frame['y']=min(frame['y'],23-max(frame['left_h'],frame['right_h'])/2)
    draw_face(d,frame,settings.get('eye_style','rounded'))
    if listening:
        # A monochrome LED effect: 3 to 5 pixels across, never fully off.
        radius=2 if math.cos(now*math.tau/1.6)>0 else 1
        d.ellipse((64-radius,60-radius,64+radius,60+radius),fill=255)

def eyes(state,c):
    while True:
        try:
            display_loop(state,c)
        except Exception as exc:
            state['oled_status']='Écran indisponible, nouvel essai'
            log.warning('OLED indisponible (%s), nouvel essai',type(exc).__name__)
        time.sleep(3)


def display_loop(state,c):
    try:
        from PIL import Image,ImageDraw
        from luma.core.interface.serial import i2c
        from luma.oled.device import ssd1306,sh1106
        device={'ssd1306':ssd1306,'sh1106':sh1106}[c['oled_driver']](i2c(port=c['oled_bus'],address=c['oled_address']),width=128,height=64)
    except Exception:
        state['oled_status']='Indisponible : vérifier bus et pilote';log.warning('OLED indisponible : vérifier bus et pilote');return
    state['oled_status']='Initialisé'
    face=Face();brightness=None;previous=None
    while True:
        try:
            now=time.monotonic();mode=state.get('face','idle'); im=Image.new('1',(128,64));d=ImageDraw.Draw(im)
            preview=mode=='setup' and now<state.get('face_preview_until',0)
            settings=state.get('face_preview_config',{}) if preview else c
            contrast=max(0,min(255,round(settings.get('eye_brightness',100)*2.55)))
            if state.get('wifi_qr'):contrast=200
            if brightness!=contrast:device.contrast(contrast);brightness=contrast
            render_eyes(d,face,state,settings,now,mode,preview)
            pixels=im.tobytes()
            if pixels!=previous:
                device.display(im)
                if previous is None:
                    log.info('OLED actif, première image envoyée')
                previous=pixels
            state['oled_status']='Affichage OK'
            if state.get('wifi_qr'):
                time.sleep(.2)
                continue
            time.sleep(max(.002,1/max(8,min(25,c.get('oled_fps',20)))-(time.monotonic()-now)))
        except Exception:previous=None;brightness=None;state['oled_status']='Erreur affichage';log.warning('Erreur affichage OLED');return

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
