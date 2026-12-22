import html, secrets, threading, urllib.parse, hmac, json, datetime as dt, subprocess, time
from .diagnostics import report
from . import settings_api
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError, available_timezones
from .alarms import Alarms, local_timestamp
from .scenarios import parse_lines
from .face import EXPRESSIONS
from .audio import devices, audio_choices, test_audio, VOICES
from .core import edit_keys, shared_pool
from . import identity, vocabulary
from .personality import style_text, PRESETS, TRAITS, DEFAULT_PERSONALITY, validate_personality
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
E=lambda s:html.escape(str(s),quote=True)
STYLE='''<meta name="viewport" content="width=device-width, initial-scale=1"><style>body{background:#10141c;color:#e8eef6;font:16px system-ui;max-width:760px;margin:auto;padding:20px}h1{color:#a7eaff}section{background:#1b2330;border:1px solid #334052;padding:18px;border-radius:16px;margin:12px 0}label{display:block;margin:12px 0 4px}input,textarea,select{box-sizing:border-box;width:100%;padding:12px;background:#101722;color:white;border:1px solid #526075;border-radius:8px;font:inherit}button{background:#b3edff;border:0;border-radius:9px;padding:13px;font-weight:bold;margin:10px 0}small{color:#a9b5c5}pre{white-space:pre-wrap;overflow-wrap:anywhere}input[type=checkbox]{width:auto} input[type=range]{padding:0;accent-color:#b3edff} nav{display:flex;flex-wrap:wrap;gap:8px} a{color:#a7eaff} nav a{padding:7px;background:#1b2330;border-radius:6px} h2{scroll-margin-top:82px}nav{position:sticky;top:0;z-index:3;background:#10141c;padding:8px 0;overflow:auto;flex-wrap:nowrap}nav a{white-space:nowrap;flex-shrink:0}details{border:1px solid #334052;padding:12px;border-radius:12px;margin:12px 0}summary{cursor:pointer;font-weight:650;color:#b3edff}button:focus-visible,a:focus-visible,input:focus-visible,select:focus-visible{outline:2px solid #b3edff;outline-offset:2px} @media(max-width:480px){body{padding:12px}section{padding:13px}} @media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important}}</style>'''
def same_token(value, expected):
    return hmac.compare_digest(value.encode('utf-8'), expected.encode('utf-8'))

def create_portal(store,state,host='192.168.77.1',port=80,*,direct=False):
    token=secrets.token_urlsafe(24); alarms=Alarms(store,state); attempts={}; attempt_lock=threading.Lock()
    class Handler(BaseHTTPRequestHandler):
        timeout=15
        def log_message(self,*a):pass
        def reply(self,body,status=200,cookie=False):
            b=('<!doctype html><html lang="fr"><meta charset="utf-8">'+STYLE+'<body>'+body+'</body></html>').encode()
            self.send_response(status);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('X-Frame-Options','DENY');self.send_header('Content-Length',str(len(b)))
            if cookie:self.send_header('Set-Cookie','manu='+token+'; HttpOnly; SameSite=Strict; Path=/')
            self.end_headers();self.wfile.write(b)
        def payload(self,content,mime='application/json',status=200):
            body=(content if isinstance(content,str) else json.dumps(content,ensure_ascii=False)).encode()
            self.send_response(status)
            self.send_header('Content-Type',mime+'; charset=utf-8')
            self.send_header('Content-Length',str(len(body)))
            self.send_header('Cache-Control','no-store')
            self.send_header('X-Frame-Options','DENY')
            self.send_header('X-Content-Type-Options','nosniff')
            self.end_headers()
            self.wfile.write(body)
        def authorized(self):return direct or any(same_token(x.strip(),'manu='+token) for x in self.headers.get('Cookie','').split(';'))
        def redirect_home(self):
            port=self.server.server_port
            url=f'http://{host}' + (f':{port}' if port!=80 else '') + '/'
            self.send_response(302)
            self.send_header('Location',url)
            self.send_header('Cache-Control','no-store')
            self.send_header('Content-Length','0')
            self.end_headers()

        def do_HEAD(self):
            if self.path!='/' or self.foreign_host():
                return self.redirect_home()
            self.send_response(200)
            self.send_header('Cache-Control','no-store')
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.end_headers()

        def foreign_host(self):
            return direct and self.headers.get('Host',host).split(':')[0]!=host

        def do_GET(self):
            if self.foreign_host():
                return self.redirect_home()
            if urllib.parse.urlsplit(self.path).path=='/diagnostics':
                if not self.authorized():return self.reply('Accès refusé',403)
                return self.reply('<h1>Diagnostic MANU</h1><pre>'+E(json.dumps(report(store,state),ensure_ascii=False,indent=2))+'</pre><a href="/">Retour</a>')
            if urllib.parse.urlsplit(self.path).path=='/export':
                if not self.authorized():return self.reply('Accès refusé',403)
                n=urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get('profile',[''])[0]
                if n not in store.config['profiles']:return self.reply('Profil inconnu',404)
                with store.connect() as db: rows=db.execute('SELECT role,content,created FROM messages WHERE profile=? ORDER BY id',(n,)).fetchall()
                b=json.dumps({'profile':n,'conversations':rows},ensure_ascii=False,indent=2).encode()
                self.send_response(200);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Disposition','attachment; filename=manu-conversations.json');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('X-Frame-Options','DENY');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
            path=urllib.parse.urlsplit(self.path).path
            if path=='/api/status':
                if not self.authorized():return self.payload({'error':'Session requise'},status=403)
                return self.payload(settings_api.status(store,state))
            if path not in ('/','/simple','/advanced'):
                return self.redirect_home()
            if not self.authorized():return self.reply('<h1>MANU • Configuration</h1><p>Utilise ce portail dans un lieu de confiance, surtout si le réseau est ouvert. Saisis le code affiché dans le terminal administrateur pour accéder aux réglages.</p><form method="post" action="/login"><input name="password" type="password" required><button>Ouvrir</button></form>')
            c=store.config
            if path=='/simple' or (direct and path=='/' and 'profile=' not in self.path):
                return self.payload(settings_api.home(store,state,token),'text/html')
            requested=urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get('profile',[''])[0]
            selected=requested if requested in c['profiles'] else c['active_profile'];p=c['profiles'][selected]
            def field(k,title,typ='text',value=None):return f'<label>{E(title)}</label><input name="{k}" type="{typ}" value="{E(c.get(k,"") if value is None else value)}">'
            def area(k,title,value=''):return f'<label>{E(title)}</label><textarea name="{k}" rows="3">{E(value)}</textarea>'
            def choice(k,title,values,current):
                labels={'rounded':'Arrondis','square':'Carrés','oval':'Ovales'} if k=='eye_style' else {}
                values=list(dict.fromkeys([current]+values))
                return f'<label for="{k}">{E(title)}</label><select id="{k}" name="{k}">'+''.join(f'<option value="{E(v)}" {"selected" if v==current else ""}>{E(labels.get(v,v)) if v else "Réglage général"}</option>' for v in values)+'</select>'
            def audio_select(k,title,cmd):
                options=audio_choices(cmd);current=c[k]
                if current not in options:options[current]='Non détecté — '+current
                return f'<label for="{k}">{E(title)}</label><select id="{k}" name="{k}">'+''.join(f'<option value="{E(v)}" {"selected" if v==current else ""}>{E(label)}</option>' for v,label in options.items())+'</select>'
            def personality_fields(prefix,values,inherit=False):
                values=values if isinstance(values,dict) else {}
                out='<details '+('' if inherit else 'open')+'><summary>Caractère et expression : réglages détaillés</summary>'
                for k,(label,opts) in PRESETS.items():
                    out+=choice(prefix+k,label,([''] if inherit else [])+opts,values.get(k,'' if inherit else DEFAULT_PERSONALITY[k]))
                for k,label in TRAITS.items():
                    val=values.get(k,'' if inherit else DEFAULT_PERSONALITY[k])
                    out+=choice(prefix+k,label,([''] if inherit else [])+[str(n) for n in range(0,101,5)],str(val))
                return out+'<small>Les réglages par personne peuvent hériter des réglages généraux. Le timbre dépend de la voix Gemini sélectionnée ; hauteur, débit et intonation sont des consignes, non des réglages acoustiques garantis.</small></details>'
            def slider(k,title,low,high):
                val=c[k]
                return f'<label for="{k}">{E(title)} : <output id="out_{k}">{val}</output> %</label><input id="{k}" name="{k}" type="range" min="{low}" max="{high}" value="{val}" oninput="document.getElementById(&quot;out_{k}&quot;).textContent=this.value">'
            opts=''.join(f'<option {"selected" if n==selected else ""}>{E(n)}</option>' for n in c['profiles'])
            history='\n'.join(f'{r}: {s}' for r,s in store.history(selected,1000))
            b='<a href="/simple">← Accueil</a><h1>Réglages avancés</h1><p><a href="/diagnostics">Diagnostic matériel et connexion</a></p><nav><a href="#wifi">Wi-Fi</a><a href="#gemini">IA</a><a href="#voice">Voix</a><a href="#people">Personnes</a><a href="#music">Musique</a><a href="#audio">Audio</a><a href="#clock">Heure &amp; réveils</a><a href="#face">Visage</a></nav><form method="post" action="/save"><input type="hidden" name="full_form" value="1"><input type="hidden" name="csrf" value="'+token+'">'
            b+='<section id="wifi"><h2>Connexion Wi-Fi</h2>'+field('wifi_ssid','Nom du réseau')+field('wifi_password','Mot de passe (vide = conserver)','password','')+field('interface','Interface Wi-Fi')+f'<label><input type="checkbox" name="open_hotspot" {"checked" if c.get("open_hotspot",True) else ""}> Hotspot K1 ouvert (sans mot de passe Wi-Fi ni code web)</label><small>Toute personne connectée peut consulter les historiques et modifier les réglages. K2 ferme le portail. Décoche pour activer WPA2 au prochain K1.</small></section>'
            pool=shared_pool(state,c['keys'])
            key_rows=''.join(f'<label><input type="checkbox" name="remove_key_{k["index"]}"> Retirer clé n°{k["index"]} — '+('active' if k['active'] else 'disponible' if k['available'] else 'refusée' if k['retry_seconds'] is None else f'pause {k["retry_seconds"]} s')+'</label>' for k in pool.status())
            b+='<section id="gemini"><h2>Gemini Live • clés API</h2>'+field('model','Identifiant du modèle')+'<p><a href="https://aistudio.google.com/apikey" target="_blank" rel="noopener noreferrer">Créer une clé Gemini dans AI Studio</a> (Internet requis ; à ouvrir avant K1).</p>'+f'<p>{len(c["keys"])} clé(s) enregistrée(s). Elles ne sont jamais affichées.</p>'+key_rows+area('keys','Nouvelles clés : une par ligne (32 maximum)')+'<label>Mode de gestion des clés</label><select name="keys_mode"><option value="append">Ajouter aux clés existantes</option><option value="replace">Remplacer la liste par les nouvelles clés</option></select><label><input type="checkbox" name="remove_keys"> Supprimer toutes les clés</label><small>Reconnexion automatique après quota sur une autre clé autorisée. Les quotas restent partagés au niveau du projet Google.</small>'+f'<input type="hidden" name="free_search_form" value="1"><label><input type="checkbox" name="free_search" {"checked" if c.get("free_search",True) else ""}> Recherche web sans clé supplémentaire</label><small>Les mots clés ou la ville sont envoyés aux services publics concernés. Web, météo, sport, actualités et autres sources. Des limites de requêtes peuvent s’appliquer.</small><label><input type="checkbox" name="search"  {"checked" if c["search"] else ""}> Recherche Google (vérifier le tarif du projet)</label></section>'
            b+='<section id="voice"><h2>Personnalité</h2>'+field('name','Nom')+choice('voice','Voix Gemini',VOICES,c['voice'])+field('tone','Tonalité')+field('speed','Débit souhaité')+area('style','Instructions pour tous (prioritaires sur le personnage et les profils)',style_text(c))+personality_fields('global_',c.get('personality',{}))+'<p>Les phrases contenant le nom suivent le renommage. Tu peux aussi les remplacer par deux commandes indépendantes.</p>'+field('wake_phrase','Phrase de réveil')+field('stop_phrase','Phrase d’arrêt immédiat (comme K3)')+field('sleep_phrase','Autre phrase de veille en conversation')+f'<label><input type="checkbox" name="auto_enroll" {"checked" if c.get("auto_enroll",True) else ""}> Autoriser la commande « apprends ma voix » (accord oral obligatoire)</label>'+field('idle_seconds','Veille automatique (secondes)','number')+'</section>'
            links=' '.join('<a style="color:#a7eaff" href="/?profile='+urllib.parse.quote(n,safe='')+'#people">'+E(n)+' ('+('voix apprise' if c['profiles'][n].get('voiceprints') else 'invité' if n=='invité' else 'à apprendre')+')</a>' for n in c['profiles'])
            b+='<section id="people"><h2>Personnes et mémoire</h2><p>'+E(len(c['profiles'])-1)+' personne(s) enregistrée(s), plus le mode invité.</p><label for="person_filter">Rechercher une personne</label><input id="person_filter" type="search" placeholder="Prénom" autocomplete="off" oninput="filterPeople()"><div id="person_links" style="display:flex;flex-wrap:wrap;gap:8px">'+links+'</div><script>function filterPeople(){const q=document.getElementById("person_filter").value.toLocaleLowerCase();for(const a of document.querySelectorAll("#person_links a")){a.hidden=!a.textContent.toLocaleLowerCase().includes(q);}}</script><input type="hidden" name="selected_profile" value="'+E(selected)+'"><h3>'+E(selected)+'</h3><label>Nouveau profil (facultatif). Saisis un prénom différent puis enregistre. Seuls les champs individuels modifiés sont repris. Après K2, donne ton accord oral et répète trois phrases. Les profils vocaux s’activent après apprentissage.</label><input name="new_profile" maxlength="60">'+area('profile_style','Instructions individuelles complémentaires',p.get('style',''))+area('profile_tone','Ton personnalisé',p.get('tone',''))+choice('profile_voice','Voix spécifique',['']+VOICES,p.get('voice',''))+field('profile_speed','Débit spécifique',value=p.get('speed',''))+area('preferences','Préférences mémorisées',p.get('preferences',''))+personality_fields('person_',p.get('personality',{}),True)
            if selected!='invité':
                b+=f'<p>Échantillons vocaux : {len(p.get("voiceprints",[]))} (2 à 3 pour un profil appris)</p><label><input type="checkbox" name="voice_consent" {"checked" if p.get("voice_consent") else ""}> Cette personne accepte la reconnaissance vocale et la mémoire individuelle.</label><label><input type="checkbox" name="enroll"> Enregistrer la voix au prochain K2 (MANU pose trois questions et demande l’accord oral)</label><label><input type="checkbox" name="forget_voice"> Supprimer les empreintes vocales</label><label><input type="checkbox" name="delete_profile"> Supprimer ce profil, ses préférences et ses conversations</label>'
            if selected!='invité':
                seen=p.get('last_seen');last=dt.datetime.fromtimestamp(seen,ZoneInfo(c.get('timezone','Europe/Paris'))).strftime('%d/%m/%Y %H:%M') if isinstance(seen,(int,float)) and 0<seen<4102444800 else 'Pas encore reconnu'
                b+='<p><small>Dernière détection : '+E(last)+' • Méthode : '+E('Inscription en discussion' if p.get('enrollment_method')=='group' else 'Apprentissage guidé')+' • Participations : '+E(p.get('sessions_seen',0))+'</small></p>'
            b+='<label><input type="checkbox" name="clear_history"> Effacer l’historique affiché</label><label><input type="checkbox" name="clear_facts"> Effacer les souvenirs structurés</label><details><summary>Souvenirs structurés</summary><pre>'+E('\n'.join(str(i)+' : '+t for i,t in store.memory.list(selected)))+'</pre></details><details><summary>Conversations enregistrées (1 000 derniers messages)</summary><pre>'+E(history)+'</pre></details><a style="color:#a7eaff" href="/export?profile='+urllib.parse.quote(selected,safe='')+'">Exporter tout l’historique</a><p></p><small>La reconnaissance à la phrase de réveil est probabiliste. Un invité n’accède à aucun autre profil. En mode collectif protégé, une personne peut rejoindre la discussion sans mot de réveil. Son profil consenti apparaît ici ; une voix ambiguë reste invitée.</small>'+f'<label><input type="checkbox" name="guest_memory" {"checked" if c.get("guest_memory") else ""}> Conserver aussi les conversations des invités (avec leur accord)</label></section>'
            b+='<section id="music"><h2>Musique et radio</h2><p>Fichiers audio dans /var/lib/manu/music. Ajoute ici tes stations radio avec leur URL directe (nom | URL, une par ligne). Chante France, FIP et FIP Rock sont incluses. MANU cherche aussi par pays, langue, style ou nom dans Radio Browser. Pour un morceau précis, dis « Fais-moi écouter Papaoutai de Stromae sur YouTube ». Donne le titre et l’artiste. Une connexion Internet est nécessaire.</p>'+area('stations','Stations radio', '\n'.join(n+' | '+u for n,u in c.get('stations',{}).items()))+'<small>Dis « mets la radio ». Pendant la diffusion, K1 baisse le volume, K2 le monte et K3 coupe la radio ou YouTube. Tu peux aussi dire « '+E(c['wake_phrase'])+' » puis « baisse le son », « monte le volume », « parle plus grave », « parle en anglais » ou « coupe la radio ».</small></section>'
            b+='<section id="clock"><h2>Heure, réveils et rappels</h2><p>Horloge actuelle : '+E(alarms.now().strftime('%d/%m/%Y · %H:%M:%S %Z'))+'</p>'+choice('timezone','Fuseau horaire',sorted(available_timezones()),c['timezone'])+choice('clock_mode','Horloge système',['auto','manual'],c['clock_mode'])+'<small>Auto : synchronisation Internet NTP. Manuel : renseigne date et heure ci-dessous si nécessaire. Un NanoPi sans RTC peut perdre l’heure après une coupure de courant.</small>'+field('manual_clock','Nouvelle date et heure locales (facultatif, mode manuel)','datetime-local','')+field('weather_city','Ville météo',value=c.get('weather_city',''))+slider('alarm_volume','Volume réveil',0,100)+'<h3>Programmer un réveil pour '+E(selected)+'</h3>'+field('alarm_label','Nom du réveil ou rappel',value='')+field('alarm_at','Date et heure locales','datetime-local','')+field('alarm_delay','OU délai (en minutes)','number','')+'<label><input type="checkbox" name="alarm_daily"> Répéter tous les jours à cette heure</label><p>Ou sélectionner les jours de répétition :</p>'+''.join(f'<label style="display:inline-block;margin-right:8px"><input type="checkbox" name="weekday_{i}">{day}</label>' for i,day in enumerate(('Lun','Mar','Mer','Jeu','Ven','Sam','Dim')))+'<h3>Actions du scénario (facultatif)</h3><p>Compose ta routine dans l’ordre, ou utilise le mode texte avancé.</p><div id="scenario_editor"></div><button type="button" onclick="addStep()">+ Ajouter une action</button><button type="button" onclick="morningRoutine()">Exemple : météo + infos + RTL2</button><details><summary>Mode texte avancé</summary><textarea name="alarm_actions" rows="5" placeholder="météo&#10;infos&#10;radio | RTL2"></textarea></details><small>Actions : sonnerie, parole | texte, blague, météo | ville, infos | thème, ia | demande, radio | nom | secondes (facultatif), musique | nom, pause | secondes, stop musique. Les données web nécessitent la recherche Google activée.</small><h3>Réveils actifs</h3>'
            rows=alarms.list()
            if rows:
                for a in rows:
                    b+=f'<p><strong>{E(a["label"])}</strong> · {E(alarms.describe(a["due"]))}<br><small>Profil : {E(a["owner"])} · n°{a["id"]} · {"/".join(("Lun","Mar","Mer","Jeu","Ven","Sam","Dim")[d] for d in a["weekdays"]) if a["weekdays"] else "quotidien" if a["daily"] else "ponctuel"} · {"sonne" if a["status"]=="ringing" else "programmé"}</small><br><label><input type="radio" name="cancel_alarm" value="{a["id"]}"> Annuler ce réveil</label></p>'
            else:b+='<p>Aucun réveil programmé.</p>'
            for a in rows:
                if a['actions']:b+='<p>Scénario n°'+str(a['id'])+' : '+E(' → '.join(x['kind']+(' : '+x['text'] if x['text'] else '') for x in a['actions']))+'</p>'
            for a in alarms.list(active=False)[-10:]:
                if a['result']:b+='<small>Dernière exécution n°'+str(a['id'])+' : '+E(a['result'])+'</small><br>'
            b+='<label><input type="checkbox" name="stop_alarm"> Arrêter la sonnerie en cours</label><label><input type="checkbox" name="snooze_alarm"> Reporter la sonnerie de 5 minutes</label><small>Commandes vocales : « Réveille-moi demain à 7 heures », « Minuteur de 10 minutes », « Encore 5 minutes », « Quelle heure est-il ? »</small></section>'
            b+='<section id="face"><h2>Visage et animations</h2><div style="background:#000;border-radius:12px;padding:12px;max-width:320px;margin:auto"><svg viewBox="0 0 128 64" style="width:100%;display:block" aria-label="Aperçu du visage de MANU"><g id="previeweyes" fill="#fff"><rect x="24" y="14" width="32" height="36" rx="9"/><rect x="72" y="14" width="32" height="36" rx="9"/><circle cx="40" cy="32" r="6" fill="#000"/><circle cx="88" cy="32" r="6" fill="#000"/></g></svg></div>'+choice('eye_style','Forme des yeux',['rounded','square','oval'],c['eye_style'])+slider('eye_brightness','Luminosité OLED',5,100)+slider('eye_speed','Vitesse des animations',40,200)+slider('eye_blink','Fréquence des clignements',25,200)+slider('eye_expressiveness','Expressivité',0,100)+'<label>Expression à tester</label><select id="preview_emotion">'+''.join(f'<option value="{v}">{label}</option>' for v,label in zip(EXPRESSIONS,['Normal','Heureux','Rire','Doux','Surpris','Triste','Énervé','Clin d’œil']))+'</select><button type="button" onclick="faceTest()">Tester sur l’OLED (5 s)</button><p id="face_result" role="status"></p><small>Les réglages du visage sont appliqués à la prévisualisation sans les sauvegarder.</small></section>'
            b+='<section id="audio"><h2>Audio et matériel</h2><p>Choisis les périphériques détectés. Recharge la page après branchement USB.</p>'+audio_select('mic','Microphone à utiliser','arecord')+audio_select('speaker','Sortie son : jack NanoHat ou USB','aplay')+'<p><a href="/advanced#audio">Actualiser les périphériques</a> (enregistre les modifications avant de recharger). Le jack apparaît quand le codec analogique H3 est actif ; USB nécessite un périphérique audio, pas seulement une prise d’alimentation.</p>'+slider('mic_gain','Gain numérique micro',0,200)+slider('noise_gate','Seuil anti-bruit (crête)',0,20)+slider('volume','Volume de la voix',0,100)+slider('music_volume','Volume musique',0,100)+"<p><button type='button' onclick='audioTest(\"speaker\")'>Tester le haut-parleur</button> <button type='button' onclick='audioTest(\"mic\")'>Tester le micro (3 s + réécoute)</button></p><p id='audio_result' role='status'></p><small>Les tests utilisent les réglages actuels, sans enregistrer ni envoyer le son. Pour le micro, parle dès que tu appuies.</small>"+field('oled_bus','Bus I2C','number')+field('oled_address','Adresse I2C en décimal','number')+field('oled_driver','Pilote OLED : ssd1306 ou sh1106')+field('speaker_threshold','Seuil reconnaissance vocale (0.50 à 0.95)',value=c.get('speaker_threshold',.72))+field('speaker_margin','Marge entre deux voix (0.05 à 0.30)',value=c.get('speaker_margin',.10))+field('response_timeout','Délai maximum première réponse (secondes)','number')+slider('oled_fps','Fluidité OLED (images/seconde)',8,25)+slider('group_turn_limit','Tours conservés dans le fil collectif',4,40)+f'<label><input type="checkbox" name="full_duplex" {"checked" if c.get("full_duplex") else ""}> Conversation simultanée (mode audio direct uniquement ; annulation d’écho recommandée)</label><label><input type="checkbox" name="speaker_guard" {"checked" if c.get("speaker_guard",True) else ""}> Identification de chaque interlocuteur pendant la discussion (mode protégé, transcription locale)</label><label><input type="checkbox" name="group_context" {"checked" if c.get("group_context",True) else ""}> Discussion collective : conserver le sujet commun entre les voix</label><label><input type="checkbox" name="quick_group_enroll" {"checked" if c.get("quick_group_enroll",True) else ""}> Inscription rapide des nouveaux participants</label><small>Les souvenirs privés ne sont pas injectés dans une session collective. Le fil partagé est temporaire, effacé en veille ou K1/K3.</small><small>Mode protégé : changement de profil automatique entre prises de parole ; l’audio brut du micro reste local. Mode direct : plus naturel et potentiellement plus rapide, mais pas de changement de profil en cours de session.</small><label><input type="checkbox" name="gpio_active_low" {"checked" if c.get("gpio_active_low") else ""}> Boutons actifs à niveau bas (redémarrage nécessaire)</label></section><button>Enregistrer</button></form><p>K2 lance directement une discussion ; K3 interrompt la parole et termine la conversation.</p>'
            b+="""<script>async function audioTest(kind){const out=document.getElementById('audio_result');out.textContent='Test en cours…';const form=document.querySelector('form[action="/save"]');const data=new URLSearchParams();for(const k of ['csrf','mic','speaker','volume','mic_gain','noise_gate'])data.set(k,form.elements[k].value);data.set('kind',kind);try{const r=await fetch('/audio-test',{method:'POST',body:data});out.textContent=r.ok?await r.text():'Test refusé : vérifier le micro ou la connexion.'}catch(e){out.textContent='Test impossible.'}}</script>"""
            b+="""<script>
            const faceForm=document.querySelector('form[action="/save"]');const eyes=document.querySelectorAll('#previeweyes rect');let t0=performance.now();
            function animateEyes(t){let k=faceForm.elements;let elapsed=(t-t0)/1000;let speed=Number(k.eye_speed.value)/100;let expressive=Number(k.eye_expressiveness.value)/100;let rate=Number(k.eye_blink.value)/100;let em=document.getElementById('preview_emotion').value;let phase=(elapsed*rate)%4.7;let blink=phase<.2?Math.max(.09,Math.abs(phase-.1)*10):1;let look=Math.sin(elapsed*.9*speed)*8*expressive;let h=36+(em==='surprise'?15:em==='soft'||em==='sad'?-12:em==='happy'||em==='laugh'?-16:0)*expressive+Math.sin(elapsed*1.6)*1.5;eyes.forEach((e,i)=>{let eh=Math.max(3,h*blink*(em==='wink'&&i===0 ? .12 : 1));const pupil=document.querySelectorAll('#previeweyes circle')[i];pupil.setAttribute('cx',(i?88:40)+look);pupil.setAttribute('r',eh<11?0:Math.min(6,(eh-5)/2));e.setAttribute('x',(i===0?24:72)+look);e.setAttribute('y',32-eh/2);e.setAttribute('height',eh);e.setAttribute('rx',Math.min(eh/2,k.eye_style.value==='square'?3:k.eye_style.value==='oval'?16:9));e.setAttribute('opacity',Number(k.eye_brightness.value)/100);});requestAnimationFrame(animateEyes)}requestAnimationFrame(animateEyes);
            async function faceTest(){const out=document.getElementById('face_result');const data=new URLSearchParams();for(const k of ['csrf','eye_style','eye_speed','eye_blink','eye_brightness','eye_expressiveness'])data.set(k,faceForm.elements[k].value);data.set('expression',document.getElementById('preview_emotion').value);try{const r=await fetch('/face-preview',{method:'POST',body:data});out.textContent=r.ok?'Aperçu envoyé. Regarde le NanoHat pendant 5 secondes.':'Aperçu refusé.'}catch(e){out.textContent='Connexion perdue.'}}
            </script>"""
            b+="""<script>
            const scenarioForm=document.querySelector('form[action="/save"]');
            const source=scenarioForm.elements.alarm_actions,editor=document.getElementById('scenario_editor');
            const kinds=[['sonnerie','Sonnerie'],['parole','Dire un texte'],['blague','Raconter une blague'],['météo','Météo'],['infos','Actualités'],['ia','Demande à MANU'],['radio','Radio'],['musique','Musique'],['pause','Attendre'],['stop musique','Arrêter la musique']];
            function syncSteps(){source.value=[...editor.children].map(row=>{let k=row.querySelector('select').value,t=row.querySelector('input[type=text]').value.replace(/[|\\r\\n]/g,' '),n=row.querySelector('input[type=number]').value;return k==='pause'?k+' | '+(n||'1'):(k==='radio'||k==='musique')?k+' | '+t+(Number(n)>0?' | '+n:''):k+(t?' | '+t:'')}).join('\\n')}
            function addStep(kind='parole',value='',seconds=''){if(editor.children.length>=12)return;const row=document.createElement('section');row.style.padding='10px';row.style.margin='6px 0';const sel=document.createElement('select');for(const [v,label] of kinds){const opt=document.createElement('option');opt.value=v;opt.textContent=label;sel.append(opt)}sel.value=kind;const text=document.createElement('input');text.type='text';text.placeholder='Texte, ville, thème ou nom de radio';text.value=value;const num=document.createElement('input');num.type='number';num.min=0;num.max=3600;num.placeholder='Durée en secondes (0 = continue)';num.value=seconds;row.append(sel,text,num);function update(){text.hidden=['pause','sonnerie','stop musique'].includes(sel.value);num.hidden=!['pause','radio','musique'].includes(sel.value);syncSteps()}sel.onchange=update;text.oninput=syncSteps;num.oninput=syncSteps;for(const [label,action] of [['↑',()=>{if(row.previousElementSibling)editor.insertBefore(row,row.previousElementSibling)}],['↓',()=>{if(row.nextElementSibling)editor.insertBefore(row.nextElementSibling,row)}],['Supprimer',()=>row.remove()]]){const btn=document.createElement('button');btn.type='button';btn.textContent=label;btn.style.marginRight='8px';btn.onclick=()=>{action();syncSteps()};row.append(btn)}editor.append(row);update()}
            function morningRoutine(){editor.replaceChildren();addStep('météo');addStep('infos');addStep('radio','RTL2');syncSteps()}
            </script>"""
            b+="""<style>
body{background:#f3f5f2;color:#182b30;max-width:680px}h1,a,summary{color:#176550}section{background:white;border:1px solid #dfe6e2;border-radius:20px;overflow-wrap:anywhere}
input,textarea,select{background:#f8faf9;border-color:#cddad6;color:#182b30;border-radius:12px;max-width:100%}
button{color:white;background:#166a55;padding:14px 20px}small{color:#546a68}section a{color:#166a55!important}
nav{display:flex;flex-wrap:wrap;gap:8px;background:#f3f5f2}section{scroll-margin-top:114px}input[type=range]{accent-color:#166a55}nav a{background:#dcece4;color:#195c4d;padding:8px 12px;border-radius:20px;text-decoration:none}
nav a.active{background:#166a55;color:white}pre{white-space:pre-wrap;overflow-wrap:anywhere}
</style><script>
function chooseSection(){
 const ss=Array.from(document.querySelectorAll('form>section[id]'));
 const selected=ss.find(s=>'#'+s.id===location.hash)||ss[0];
 ss.forEach(s=>s.hidden=s!==selected);
 document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('active',a.hash==='#'+selected.id));
 window.scrollTo(0,0)
}
window.addEventListener('hashchange',chooseSection);chooseSection();
</script>"""
            self.reply(b)
        def do_POST(self):
            try:
                n=int(self.headers.get('Content-Length','0'))
                if n>65536 or n<0:return self.reply('Requête invalide',400)
                data={k:v[-1] for k,v in urllib.parse.parse_qs(self.rfile.read(n).decode(),keep_blank_values=True).items()}
            except Exception:return self.reply('Requête invalide',400)
            if self.path=='/api/settings':
                if not self.authorized() or not same_token(data.get('csrf',''),token):
                    return self.payload({'error':'Page expirée. Recharge les réglages.'},status=403)
                try:result=settings_api.update(store,state,data)
                except ValueError as exc:return self.payload({'error':str(exc)},status=400)
                except OSError:return self.payload({'error':'Enregistrement impossible.'},status=500)
                if 'application/json' in self.headers.get('Accept',''):
                    return self.payload(result)
                return self.reply('<h1>Réglages enregistrés</h1><p>'+E(result['confirmation'])+'</p><a href="/simple">Retour</a>')
            if self.path=='/login':
                ip=self.client_address[0]; now=time.monotonic()
                with attempt_lock:
                    history=[t for t in attempts.get(ip,[]) if now-t<60]
                    if len(history)>=5:return self.reply('Trop de tentatives. Réessaie dans une minute.',429)
                    attempts[ip]=history+[now]
                if same_token(data.get('password',''),store.ap_password):return self.reply('<h1>Connecté</h1><a href="/">Ouvrir les réglages</a><script>location.replace("/")</script>',cookie=True)
                return self.reply('Code incorrect. <a href="/">Réessayer</a>',403)
            if self.path=='/face-preview':
                if not self.authorized() or not same_token(data.get('csrf',''),token):return self.reply('Accès refusé',403)
                trial=dict(store.config)
                for k,low,high in [('eye_speed',40,200),('eye_blink',25,200),('eye_brightness',5,100),('eye_expressiveness',0,100)]:
                    try:trial[k]=max(low,min(high,int(data[k])))
                    except (KeyError,ValueError):pass
                if data.get('eye_style') in ('rounded','square','oval'):trial['eye_style']=data['eye_style']
                # Only expose eye parameters to the display thread.
                state['face_preview_config']={k:v for k,v in trial.items() if k.startswith('eye_')};state['face_preview_emotion']=data.get('expression') if data.get('expression') in EXPRESSIONS else 'normal';state['face_preview_until']=time.monotonic()+5
                return self.reply('Aperçu envoyé')
            if self.path=='/audio-test':
                if not self.authorized() or not same_token(data.get('csrf',''),token):return self.reply('Accès refusé',403)
                if data.get('kind')=='mic' and state.get('muted'):return self.reply('Micro coupé.',403)
                trial=dict(store.config)
                for k,cmd in [('mic','arecord'),('speaker','aplay')]:
                    if data.get(k) in [*audio_choices(cmd),trial[k]]:trial[k]=data[k]
                for k,high in [('mic_gain',200),('noise_gate',20),('volume',100)]:
                    try:trial[k]=max(0,min(high,int(data[k])))
                    except (KeyError,ValueError):pass
                state['audio_test_active']=True
                try:msg=test_audio(data.get('kind'),trial).encode()
                finally:state['audio_test_active']=False
                self.send_response(200);self.send_header('Content-Type','text/plain; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(msg)));self.end_headers();self.wfile.write(msg);return
            if self.path!='/save' or not self.authorized() or not same_token(data.get('csrf',''),token):return self.reply('Accès refusé',403)
            c=store.config;notices=[]
            with store.lock:
                try:patch=identity.resolve(c,data,state)
                except ValueError as exc:return self.reply(E(exc),400)
                if len(data.get('style',''))>4000:return self.reply('Limite les instructions à 4 000 caractères.',400)
                full=data.get('full_form')=='1'
                old=data.get('selected_profile',c['active_profile']);old=old if old in c['profiles'] else 'invité'
                new=identity.label(data.get('new_profile',''))
                if new and (len(new)>60 or not vocabulary.words(new)):return self.reply('Vérifie le prénom du nouveau profil.',400)
                creating=bool(new and vocabulary.plain(new) not in {vocabulary.plain(n) for n in c['profiles']})
                if new and not creating:return self.reply('Ce prénom existe déjà. Sélectionne le profil correspondant.',400)
                before=(c['name'],c['style'],c['tone'],c['speed'])
                c.update(patch)
                if creating:
                    # The browser posts every field for the previously displayed person.
                    previous=c['profiles'][old]
                    for k in ('voice','speed','tone','style','preferences'):
                        field=k if k=='preferences' else 'profile_'+k
                        if data.get(field,'').replace('\r\n','\n')==previous.get(k,'').replace('\r\n','\n'):
                            data.pop(field,None)
                    for k,v in previous.get('personality',{}).items():
                        if data.get('person_'+k)==str(v):data.pop('person_'+k)
                    old=new;c['profiles'][old]={'style':'','tone':'','preferences':'','personality':{},'voice_consent':False}
                p=c['profiles'][old]
                previous_instructions=tuple(p.get(k,'') for k in ('style','tone','speed','preferences'))
                for key in ('voice','tone','speed','style','model','wifi_ssid','interface','oled_driver','sleep_phrase'):
                    if key in data:c[key]=data[key].replace('\r\n','\n').strip()[:4000]
                for k,cmd in [('mic','arecord'),('speaker','aplay')]:
                    if data.get(k) in [*audio_choices(cmd),c[k]]:c[k]=data[k]
                for key in ('oled_bus','oled_address','idle_seconds','volume'):
                    try:c[key]=int(data[key])
                    except (ValueError,KeyError):pass
                for k,high in [('mic_gain',200),('noise_gate',20),('music_volume',100),('alarm_volume',100),('eye_expressiveness',100)]:
                    try:c[k]=max(0,min(high,int(data[k])))
                    except (KeyError,ValueError):pass
                for k,low,high in [('eye_speed',40,200),('eye_blink',25,200),('eye_brightness',5,100)]:
                    try:c[k]=max(low,min(high,int(data[k])))
                    except (KeyError,ValueError):pass
                if data.get('eye_style') in ('rounded','square','oval'):c['eye_style']=data['eye_style']
                if 'weather_city' in data:c['weather_city']=data['weather_city'].strip()[:150]
                if 'timezone' in data:
                    try:
                        if data['timezone'] not in available_timezones():raise ValueError('Fuseau horaire inconnu')
                        ZoneInfo(data['timezone']);c['timezone']=data['timezone']
                    except (ValueError,ZoneInfoNotFoundError):notices.append('Fuseau horaire invalide ; ancien réglage conservé.')
                if data.get('clock_mode') in ('auto','manual'):
                    try:
                        mode=data['clock_mode'];stamp=None
                        if data.get('manual_clock'):
                            if mode!='manual':raise ValueError('Sélectionne le mode manuel pour régler la date.')
                            stamp=local_timestamp(dt.datetime.fromisoformat(data['manual_clock']),c['timezone'])
                        # Never change the development host clock in demo mode.
                        if host=='192.168.77.1':
                            subprocess.run(['timedatectl','set-timezone',c['timezone']],check=True,timeout=8,capture_output=True)
                            subprocess.run(['timedatectl','set-ntp','true' if mode=='auto' else 'false'],check=True,timeout=8,capture_output=True)
                            if stamp is not None:subprocess.run(['date','--set=@'+str(int(stamp))],check=True,timeout=8,capture_output=True)
                        c['clock_mode']=mode
                    except (ValueError,OverflowError,OSError,subprocess.SubprocessError) as e:notices.append('Horloge : réglage non appliqué. Vérifie le mode NTP et la date.')
                c['idle_seconds']=max(15,min(3600,c['idle_seconds']));c['volume']=max(0,min(100,c['volume']));c['oled_bus']=max(0,min(16,c['oled_bus']));c['oled_address']=max(3,min(119,c['oled_address']))
                if c['oled_driver'] not in ('ssd1306','sh1106'):c['oled_driver']='ssd1306'
                if c['voice'] not in VOICES:c['voice']='Puck'
                try:c['speaker_threshold']=max(.5,min(.95,float(data.get('speaker_threshold',c.get('speaker_threshold',.72)))))
                except ValueError:pass
                if data.get('wifi_password'):c['wifi_password']=data['wifi_password']
                removed=[i for i in range(1,len(c['keys'])+1) if 'remove_key_'+str(i) in data]
                c['keys']=edit_keys(c['keys'],data.get('keys',''),'clear' if 'remove_keys' in data else data.get('keys_mode','replace'),removed)
                shared_pool(state,c['keys'])
                try:c['speaker_margin']=max(.05,min(.30,float(data.get('speaker_margin',c.get('speaker_margin',.10)))))
                except ValueError:pass
                for k,low,high in [('response_timeout',10,120),('oled_fps',8,25),('group_turn_limit',4,40)]:
                    try:c[k]=max(low,min(high,int(data[k])))
                    except (KeyError,ValueError):pass
                if full or 'search' in data:c['search']='search' in data
                if 'free_search_form' in data:c['free_search']='free_search' in data
                if not c.get('sleep_phrase','').strip():c['sleep_phrase']='ta gueule wesh'
                for flag in ('guest_memory','full_duplex','gpio_active_low','open_hotspot','auto_enroll','speaker_guard','group_context','quick_group_enroll'):
                    if full or flag in data:c[flag]=flag in data
                c['personality']=validate_personality({k:data.get('global_'+k) for k in (*PRESETS,*TRAITS)}) if any('global_'+k in data for k in (*PRESETS,*TRAITS)) else c.get('personality',{})
                if 'stations' in data:c['stations']={}
                for line in data.get('stations','').splitlines():
                    name,sep,url=line.partition('|')
                    if sep and name.strip() and url.strip().startswith(('https://','http://')):c['stations'][name.strip()[:100]]=url.strip()[:2048]
                for k in ('voice','speed'):
                    if 'profile_'+k in data:p[k]=data['profile_'+k][:100]
                if any('person_'+k in data for k in (*PRESETS,*TRAITS)):p['personality']=validate_personality({k:data.get('person_'+k) for k in (*PRESETS,*TRAITS)},True)
                if not creating and old!='invité':
                    if full or 'voice_consent' in data:p['voice_consent']='voice_consent' in data
                    if not p.get('voice_consent') or 'forget_voice' in data:p.pop('voiceprints',None)
                    if 'enroll' in data and 'forget_voice' not in data:c['enroll_profile']=old
                    elif c.get('enroll_profile')==old and ('forget_voice' in data or (full and not p.get('voice_consent'))):c['enroll_profile']=''
                for k,form in [('style','profile_style'),('tone','profile_tone'),('preferences','preferences')]:
                    if form in data:p[k]=data[form].replace('\r\n','\n')[:8000 if k=='preferences' else 4000]
                if before!=(c['name'],c['style'],c['tone'],c['speed']):c['instruction_epoch']=secrets.token_hex(8)
                if previous_instructions!=tuple(p.get(k,'') for k in ('style','tone','speed','preferences')):
                    p['instruction_epoch']=secrets.token_hex(8)
                if 'clear_history' in data:store.clear(old)
                if 'clear_facts' in data:store.clear_facts(old);p['preferences']=''
                if not creating and old!='invité' and 'delete_profile' in data:
                    store.clear(old);store.clear_facts(old);c['profiles'].pop(old,None)
                    with store.connect() as db:db.execute('DELETE FROM alarms WHERE owner=?',(old,))
                    if c.get('enroll_profile')==old:c['enroll_profile']=''
                    if c['active_profile']==old:c['active_profile']='invité'
                if creating:
                    c['active_profile']=old;c['enroll_profile']=old;p['voice_consent']=False
                elif old in c['profiles']:c['active_profile']=old
                store.save()
                try:
                    if data.get('alarm_at') or data.get('alarm_delay'):
                        if data.get('alarm_at') and data.get('alarm_delay'):raise ValueError('Choisis soit une date, soit un délai.')
                        when=dt.datetime.fromisoformat(data['alarm_at']) if data.get('alarm_at') else None
                        if old not in c['profiles']:raise ValueError('Profil supprimé ; sélectionne un autre profil.')
                        schedule={'hour':when.hour,'minute':when.minute,'date':when.date().isoformat()} if when else {'seconds':int(data['alarm_delay'])*60}
                        result=alarms.create(old,data.get('alarm_label') or 'Réveil',**schedule,daily='alarm_daily' in data,weekdays=[i for i in range(7) if 'weekday_'+str(i) in data],actions=parse_lines(data.get('alarm_actions','')))
                        notices.append(result['message'])
                    if data.get('cancel_alarm'):notices.append(alarms.cancel(None,int(data['cancel_alarm'])))
                    if 'snooze_alarm' in data:notices.append(alarms.stop(5))
                    elif 'stop_alarm' in data:notices.append(alarms.stop())
                except (ValueError,TypeError,OverflowError) as e:notices.append('Réveil : '+str(e))
            self.reply('<h1>Réglages enregistrés</h1>'+''.join('<p>'+E(n)+'</p>' for n in notices)+'<p>'+E(identity.confirmation(c))+'</p><a href="/">Retour</a>')
    server=ThreadingHTTPServer((host,port),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();return server
