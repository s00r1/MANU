import html, secrets, threading, urllib.parse, hmac, json
from .audio import devices, test_audio, VOICES
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
E=lambda s:html.escape(str(s),quote=True)
STYLE='''<meta name="viewport" content="width=device-width, initial-scale=1"><style>body{background:#10141c;color:#e8eef6;font:16px system-ui;max-width:760px;margin:auto;padding:20px}h1{color:#a7eaff}section{background:#1b2330;border:1px solid #334052;padding:18px;border-radius:16px;margin:12px 0}label{display:block;margin:12px 0 4px}input,textarea,select{box-sizing:border-box;width:100%;padding:12px;background:#101722;color:white;border:1px solid #526075;border-radius:8px;font:inherit}button{background:#b3edff;border:0;border-radius:9px;padding:13px;font-weight:bold;margin:10px 0}small{color:#a9b5c5}pre{white-space:pre-wrap;overflow-wrap:anywhere}input[type=checkbox]{width:auto} input[type=range]{padding:0;accent-color:#b3edff} nav{display:flex;flex-wrap:wrap;gap:8px} a{color:#a7eaff} nav a{padding:7px;background:#1b2330;border-radius:6px} h2{scroll-margin-top:12px}</style>'''
def create_portal(store,state,host='192.168.77.1',port=80):
    token=secrets.token_urlsafe(24)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*a):pass
        def reply(self,body,status=200,cookie=False):
            b=('<!doctype html><html lang="fr"><meta charset="utf-8">'+STYLE+'<body>'+body+'</body></html>').encode()
            self.send_response(status);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('X-Frame-Options','DENY');self.send_header('Content-Length',str(len(b)))
            if cookie:self.send_header('Set-Cookie','manu='+token+'; HttpOnly; SameSite=Strict; Path=/')
            self.end_headers();self.wfile.write(b)
        def authorized(self):return any(hmac.compare_digest(x.strip(),'manu='+token) for x in self.headers.get('Cookie','').split(';'))
        def do_GET(self):
            if urllib.parse.urlsplit(self.path).path=='/export':
                if not self.authorized():return self.reply('Accès refusé',403)
                n=urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get('profile',[''])[0]
                if n not in store.config['profiles']:return self.reply('Profil inconnu',404)
                with store.connect() as db: rows=db.execute('SELECT role,content,created FROM messages WHERE profile=? ORDER BY id',(n,)).fetchall()
                b=json.dumps({'profile':n,'conversations':rows},ensure_ascii=False,indent=2).encode()
                self.send_response(200);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Disposition','attachment; filename=manu-conversations.json');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('X-Frame-Options','DENY');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
            if self.path.split('?')[0]!='/':
                self.send_response(302);self.send_header('Location',f'http://{host}:{port}/' if port!=80 else f'http://{host}/');self.end_headers();return
            if not self.authorized():return self.reply('<h1>MANU • Configuration</h1><p>Saisis le code affiché sur son écran.</p><form method="post" action="/login"><input name="password" type="password" required><button>Ouvrir</button></form>')
            c=store.config
            requested=urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get('profile',[''])[0]
            selected=requested if requested in c['profiles'] else c['active_profile'];p=c['profiles'][selected]
            def field(k,title,typ='text',value=None):return f'<label>{E(title)}</label><input name="{k}" type="{typ}" value="{E(c.get(k,"") if value is None else value)}">'
            def area(k,title,value=''):return f'<label>{E(title)}</label><textarea name="{k}" rows="3">{E(value)}</textarea>'
            def choice(k,title,values,current):
                values=list(dict.fromkeys([current]+values))
                return f'<label for="{k}">{E(title)}</label><select id="{k}" name="{k}">'+''.join(f'<option value="{E(v)}" {"selected" if v==current else ""}>{E(v) if v else "Réglage général"}</option>' for v in values)+'</select>'
            def slider(k,title,low,high):
                val=c[k]
                return f'<label for="{k}">{E(title)} : <output id="out_{k}">{val}</output> %</label><input id="{k}" name="{k}" type="range" min="{low}" max="{high}" value="{val}" oninput="document.getElementById(&quot;out_{k}&quot;).textContent=this.value">'
            opts=''.join(f'<option {"selected" if n==selected else ""}>{E(n)}</option>' for n in c['profiles'])
            history='\n'.join(f'{r}: {s}' for r,s in store.history(selected,1000))
            b='<h1>◕ ◕ MANU</h1><p>Configuration locale • Français uniquement</p><nav><a href="#wifi">Wi-Fi</a><a href="#gemini">IA</a><a href="#voice">Voix</a><a href="#people">Personnes</a><a href="#music">Musique</a><a href="#audio">Audio</a></nav><form method="post" action="/save"><input type="hidden" name="csrf" value="'+token+'">'
            b+='<section id="wifi"><h2>Connexion Wi-Fi</h2>'+field('wifi_ssid','Nom du réseau')+field('wifi_password','Mot de passe (vide = conserver)','password','')+field('interface','Interface Wi-Fi')+'</section>'
            b+='<section id="gemini"><h2>Gemini Live</h2>'+field('model','Identifiant du modèle')+f'<p>{len(c["keys"])} clé(s) enregistrée(s). Une clé par ligne ; laisser vide pour conserver les clés.</p>'+area('keys','Remplacer les clés (projets autorisés)')+'<label><input type="checkbox" name="remove_keys"> Supprimer toutes les clés</label>'+f'<label><input type="checkbox" name="search" {"checked" if c["search"] else ""}> Recherche Google (vérifier le tarif du projet)</label></section>'
            b+='<section id="voice"><h2>Personnalité</h2>'+field('name','Nom')+choice('voice','Voix Gemini',VOICES,c['voice'])+field('tone','Tonalité')+field('speed','Débit souhaité')+area('style','Langage et comportement',c['style'])+field('wake_phrase','Phrase de réveil')+field('sleep_phrase','Phrase de mise en veille')+field('idle_seconds','Veille automatique (secondes)','number')+'</section>'
            links=' '.join('<a style="color:#a7eaff" href="/?profile='+urllib.parse.quote(n,safe='')+'">'+E(n)+'</a>' for n in c['profiles'])
            b+='<section id="people"><h2>Personnes et mémoire</h2><p>Profils : '+links+'</p><input type="hidden" name="selected_profile" value="'+E(selected)+'"><h3>'+E(selected)+'</h3><label>Nouveau profil (facultatif)</label><input name="new_profile">'+area('profile_style','Langage du profil',p.get('style',''))+area('profile_tone','Ton personnalisé',p.get('tone',''))+choice('profile_voice','Voix spécifique',['']+VOICES,p.get('voice',''))+field('profile_speed','Débit spécifique',value=p.get('speed',''))+area('preferences','Préférences mémorisées',p.get('preferences',''))
            if selected!='invité':
                b+=f'<p>Échantillons vocaux : {len(p.get("voiceprints",[]))}/3</p><label><input type="checkbox" name="voice_consent" {"checked" if p.get("voice_consent") else ""}> Cette personne accepte la reconnaissance vocale et la mémoire individuelle.</label><label><input type="checkbox" name="enroll"> Enregistrer la voix au prochain K2 (3 phrases de 5 secondes, avec pauses)</label><label><input type="checkbox" name="forget_voice"> Supprimer les empreintes vocales</label><label><input type="checkbox" name="delete_profile"> Supprimer ce profil, ses préférences et ses conversations</label>'
            b+='<label><input type="checkbox" name="clear_history"> Effacer l’historique affiché</label><details><summary>Conversations enregistrées (1 000 derniers messages)</summary><pre>'+E(history)+'</pre></details><a style="color:#a7eaff" href="/export?profile='+urllib.parse.quote(selected,safe='')+'">Exporter tout l’historique</a><p></p><small>La reconnaissance à la phrase de réveil est probabiliste. Un invité n’accède à aucun autre profil. Une nouvelle personne doit réveiller MANU après une mise en veille.</small>'+f'<label><input type="checkbox" name="guest_memory" {"checked" if c.get("guest_memory") else ""}> Conserver aussi les conversations des invités (avec leur accord)</label></section>'
            b+='<section id="music"><h2>Musique et radio</h2><p>Fichiers audio dans /var/lib/manu/music. Ajoute ici tes stations radio avec leur URL directe (nom | URL, une par ligne).</p>'+area('stations','Stations radio', '\n'.join(n+' | '+u for n,u in c.get('stations',{}).items()))+'<small>Dis « lance la musique », « joue la radio [nom] » ou « arrête la musique ».</small></section>'
            b+='<section id="audio"><h2>Audio et matériel</h2><p>Choisis les périphériques détectés. Recharge la page après branchement USB.</p>'+choice('mic','Micro',devices('arecord'),c['mic'])+choice('speaker','Haut-parleur',devices('aplay'),c['speaker'])+slider('mic_gain','Gain numérique micro',0,200)+slider('noise_gate','Seuil anti-bruit (crête)',0,20)+slider('volume','Volume de la voix',0,100)+slider('music_volume','Volume musique',0,100)+"<p><button type='button' onclick='audioTest(\"speaker\")'>Tester le haut-parleur</button> <button type='button' onclick='audioTest(\"mic\")'>Tester le micro (3 s + réécoute)</button></p><p id='audio_result' role='status'></p><small>Les tests utilisent les réglages actuels, sans enregistrer ni envoyer le son. Pour le micro, parle dès que tu appuies.</small>"+field('oled_bus','Bus I2C','number')+field('oled_address','Adresse I2C en décimal','number')+field('oled_driver','Pilote OLED : ssd1306 ou sh1106')+field('speaker_threshold','Seuil reconnaissance vocale (0.50 à 0.95)',value=c.get('speaker_threshold',.72))+f'<label><input type="checkbox" name="full_duplex" {"checked" if c.get("full_duplex") else ""}> Conversation simultanée (micro avec annulation d’écho recommandé)</label><label><input type="checkbox" name="gpio_active_low" {"checked" if c.get("gpio_active_low") else ""}> Boutons actifs à niveau bas (redémarrage nécessaire)</label></section><button>Enregistrer</button></form><p>Appuie sur K2 pour lancer MANU. K3 coupe le micro.</p>'
            b+="""<script>async function audioTest(kind){const out=document.getElementById('audio_result');out.textContent='Test en cours…';const form=document.querySelector('form[action="/save"]');const data=new URLSearchParams();for(const k of ['csrf','mic','speaker','volume','mic_gain','noise_gate'])data.set(k,form.elements[k].value);data.set('kind',kind);try{const r=await fetch('/audio-test',{method:'POST',body:data});out.textContent=r.ok?await r.text():'Test refusé : vérifier le micro ou la connexion.'}catch(e){out.textContent='Test impossible.'}}</script>"""
            self.reply(b)
        def do_POST(self):
            try:
                n=int(self.headers.get('Content-Length','0'))
                if n>65536 or n<0:return self.reply('Requête invalide',400)
                data={k:v[-1] for k,v in urllib.parse.parse_qs(self.rfile.read(n).decode(),keep_blank_values=True).items()}
            except Exception:return self.reply('Requête invalide',400)
            if self.path=='/login':
                if hmac.compare_digest(data.get('password',''),store.ap_password):return self.reply('<h1>Connecté</h1><a href="/">Ouvrir les réglages</a><script>location.replace("/")</script>',cookie=True)
                return self.reply('Code incorrect. <a href="/">Réessayer</a>',403)
            if self.path=='/audio-test':
                if not self.authorized() or not hmac.compare_digest(data.get('csrf',''),token):return self.reply('Accès refusé',403)
                if data.get('kind')=='mic' and state.get('muted'):return self.reply('Micro coupé par K3.',403)
                trial=dict(store.config)
                for k,cmd in [('mic','arecord'),('speaker','aplay')]:
                    if data.get(k) in devices(cmd)+[trial[k]]:trial[k]=data[k]
                for k,high in [('mic_gain',200),('noise_gate',20),('volume',100)]:
                    try:trial[k]=max(0,min(high,int(data[k])))
                    except (KeyError,ValueError):pass
                msg=test_audio(data.get('kind'),trial).encode();self.send_response(200);self.send_header('Content-Type','text/plain; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(msg)));self.end_headers();self.wfile.write(msg);return
            if self.path!='/save' or not self.authorized() or not hmac.compare_digest(data.get('csrf',''),token):return self.reply('Accès refusé',403)
            c=store.config
            with store.lock:
                old=data.get('selected_profile',c['active_profile']);old=old if old in c['profiles'] else 'invité';p=c['profiles'][old]
                for key in ('name','voice','tone','speed','style','model','wifi_ssid','interface','mic','speaker','oled_driver','wake_phrase','sleep_phrase'):
                    if key in data:c[key]=data[key].strip()[:4000]
                for key in ('oled_bus','oled_address','idle_seconds','volume'):
                    try:c[key]=int(data[key])
                    except (ValueError,KeyError):pass
                for k,high in [('mic_gain',200),('noise_gate',20),('music_volume',100)]:
                    try:c[k]=max(0,min(high,int(data[k])))
                    except (KeyError,ValueError):pass
                c['idle_seconds']=max(15,min(3600,c['idle_seconds']));c['volume']=max(0,min(100,c['volume']))
                try:c['speaker_threshold']=max(.5,min(.95,float(data.get('speaker_threshold',.72))))
                except ValueError:pass
                if data.get('wifi_password'):c['wifi_password']=data['wifi_password']
                if data.get('keys','').strip():c['keys']=list(dict.fromkeys(x.strip() for x in data['keys'].splitlines() if x.strip()))
                if 'remove_keys' in data:c['keys']=[]
                c['search']='search' in data
                for flag in ('guest_memory','full_duplex','gpio_active_low'):c[flag]=flag in data
                c['stations']={}
                for line in data.get('stations','').splitlines():
                    name,sep,url=line.partition('|')
                    if sep and name.strip() and url.strip().startswith(('https://','http://')):c['stations'][name.strip()[:100]]=url.strip()[:2048]
                p['voice']=data.get('profile_voice','')[:100];p['speed']=data.get('profile_speed','')[:100]
                if old!='invité':
                    p['voice_consent']='voice_consent' in data
                    if not p['voice_consent'] or 'forget_voice' in data:p.pop('voiceprints',None)
                    if 'enroll' in data and p['voice_consent']:c['enroll_profile']=old
                    elif c.get('enroll_profile')==old:c['enroll_profile']=''
                for k,form in [('style','profile_style'),('tone','profile_tone'),('preferences','preferences')]:p[k]=data.get(form,'')[:4000]
                if 'clear_history' in data:store.clear(old)
                if old!='invité' and 'delete_profile' in data:
                    store.clear(old);c['profiles'].pop(old,None)
                    if c.get('enroll_profile')==old:c['enroll_profile']=''
                    if c['active_profile']==old:c['active_profile']='invité'
                new=data.get('new_profile','').strip()[:60]
                if new:c['profiles'].setdefault(new,{'style':'','tone':'','preferences':''});c['active_profile']=new
                elif old in c['profiles']:c['active_profile']=old
                store.save()
            self.reply('<h1>Enregistré ✓</h1><p>Appuie sur K2 pour démarrer, ou retourne aux réglages.</p><a href="/">Retour</a>')
    server=ThreadingHTTPServer((host,port),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();return server
