"""Local, opt-in enrolment. Unknown voices never inherit another person's memory."""
import asyncio,re,math,time,json,logging
from .local import normalize,cosine,identify,open_mic,terminate
from .audio import normalize_audio
from .voice import phrases

log=logging.getLogger('manu')
# Fast first pass only. A free-form retry accepts names outside this vocabulary.
NAME_HINTS=["je m'appelle","mon prénom est","je suis",*["pierre","paul","marie","jean","alice","luc","claire","thomas","julie","louis","sophie","nicolas","pauline","maxime","hugo","emma","michel","lucas","marc","david"]]
PHRASES=(
    'ce matin je vais au marché pour acheter des fruits et des légumes',
    'je parle tranquillement pour apprendre à reconnaître ma voix',
    'demain après le déjeuner nous irons nous promener au bord de la mer',
)
INTRO=re.compile(r"^(?:(?:bonjour|salut|wesh)(?: manu)?[ ,]+)?(?:je m['’ ]?appell?e?|mon (?:pré)?nom (?:est|c['’ ]est)|moi c['’ ]est|c['’ ]est|je suis)\s+",re.I)

def introduced_name(text):
    text=str(text).strip()
    if not INTRO.match(text):return ''
    value=INTRO.sub('',text,count=1)
    return extract_name(re.split(r"[,.;!?]|\s+(?:et|je|j['’]ai|pour)\b",value,maxsplit=1,flags=re.I)[0])

def extract_name(text):
    text=str(text).strip().lower()
    text=INTRO.sub('',text,count=1)
    text=re.sub(r"^[\s,.:;!?]+|[\s,.:;!?]+$",'',text)
    if not 1<=len(text)<=60 or not re.fullmatch(r"[a-zà-öø-ÿ]+(?:[ '-][a-zà-öø-ÿ]+){0,3}",text):return ''
    if normalize(text) in ('non','oui','invite','je ne sais pas','pas maintenant','annuler','stop','personne','manu','bonjour','salut','wesh manu','pardon','merci'):return ''
    return text.title()

def consent(text):
    value=normalize(text)
    return value in ('oui','oui je suis d accord','je suis d accord','oui j accepte','j accepte','oui je consens','oui bien sur')

def voice_vector(result):
    if not isinstance(result,dict) or result.get('spk_frames',0)<80:return None
    v=result.get('spk')
    if not isinstance(v,list) or not v or not all(isinstance(x,(int,float)) and math.isfinite(x) for x in v):return None
    return v if sum(x*x for x in v)>0 else None

def matching_name(profiles,name):
    return next((n for n in profiles if normalize(n)==normalize(name)),None)

async def ask(local,prompt,seconds=25,phrase=None):
    """Stop recording during prompt; capture only the answer locally."""
    local.state['face']='think';local.state['message']=prompt
    # Prepare the decoder before speaking so the first syllable is not lost.
    def prepare():
        if not phrase:return local.speech.recognizer()
        choices=phrase if isinstance(phrase,list) else [phrase]
        grammar=json.dumps([*choices,'[unk]'],ensure_ascii=False)
        r=local.speech.cls(local.speech.model,16000,grammar)
        r.SetSpkModel(local.speech.spk)
        return r
    r=await asyncio.to_thread(prepare)
    await local.say(prompt)
    mic=await open_mic(local.store.config)
    local.state['face']='enroll'
    until=time.monotonic()+seconds
    try:
        while time.monotonic()<until:
            chunk=await asyncio.wait_for(mic.stdout.readexactly(3200),min(5,max(.05,until-time.monotonic())))
            result=await asyncio.to_thread(local.speech.feed,r,normalize_audio(chunk,local.store.config))
            if result and (result.get('text','').strip() or (phrase and voice_vector(result))):
                log.info('Réponse locale reçue, voix exploitable=%s',bool(voice_vector(result)))
                return result
    except (asyncio.TimeoutError,asyncio.IncompleteReadError):pass
    finally:
        local.state['face']='think'
        await terminate(mic)
    log.info('Aucune réponse vocale exploitable dans le délai')
    return {}

async def already_known(local,name):
    if not local.store.config.get('speaker_guard',True):
        await local.say('Ta voix est déjà enregistrée. Choisis Profils vocaux dans Conversation avec K1, puis enregistre et appuie sur K2.')
        return 'invité'
    await local.say('Je te reconnais, '+name+'. Ton profil existe déjà. Je t’écoute.')
    return name


async def enroll(local,initial=None,target=None):
    """Existing names are never overwritten by an unrecognised voice."""
    store=local.store;c=store.config;state=local.state
    state['onboarding']=True
    try:
        first=voice_vector(initial or {})
        known=identify(c['profiles'],first,c['speaker_threshold'],c.get('speaker_margin',.10))
        if not target and known!='invité':return await already_known(local,known)
        if not target:
            registered=any(p.get('voice_consent') and p.get('voiceprints')
                           for p in c['profiles'].values())
            if registered:
                sample=await ask(local,'Pour vérifier ta voix, répète après moi. '+PHRASES[1],phrase=PHRASES[1])
            else:
                sample=initial or {}
                if not introduced_name(sample.get('text','')):
                    sample=await ask(local,'Bonjour ! Présente-toi en disant je m’appelle, puis ton prénom.',phrase=NAME_HINTS)
            v=voice_vector(sample)
            known=identify(c['profiles'],v,c['speaker_threshold'],c.get('speaker_margin',.10))
            if known!='invité':return await already_known(local,known)
            name=introduced_name(sample.get('text',''))
            if not name and sample.get('text','').strip().lower() in NAME_HINTS[3:]:
                name=extract_name(sample['text'])
            if not name:
                answer=await ask(local,'Quel est ton prénom ? Dis seulement ton prénom.')
                name=extract_name(answer.get('text',''))
            if not name:
                await local.say('Je n’ai pas compris le prénom. Aucun profil enregistré. Dis '+c['wake_phrase']+' pour réessayer.')
                return 'invité'
            if matching_name(c['profiles'],name):
                await local.say('Ce prénom existe déjà, mais je ne reconnais pas assez bien ta voix. Avec K1, ouvre Profils, choisis ton prénom, coche Enregistrer la voix au prochain K2, puis enregistre et appuie sur K2.')
                return 'invité'
        else:
            name=target
            if name not in c['profiles'] or name=='invité':return 'invité'
        answer=await ask(local,'J’ai compris '+name+'. Si le prénom est faux, dis non. Acceptes-tu que je garde ton prénom, ton empreinte vocale et tes conversations sur cet appareil ? Les échanges en ligne sont envoyés à Gemini. Dis oui ou non.')
        if not answer.get('text','').strip():
            await local.say('Je n’ai pas entendu ton accord. Je n’ai rien enregistré.')
            return 'invité'
        if not consent(answer.get('text','')):
            await local.say('D’accord, tu peux discuter avec moi en invité, sans inscription.')
            return 'invité'
        vectors=[]
        for i,q in enumerate(PHRASES):
            for attempt in range(2):
                prompt=(f'Phrase {i+1} sur trois. Répète après moi. ' if attempt==0 else
                        'Je n’ai pas pu vérifier ta voix. Répète lentement, sans pause. ')
                result=await ask(local,prompt+q+'.' if attempt else phrases[('first','second','third')[i]],phrase=q)
                vector=voice_vector(result)
                if vector and (not vectors or min(cosine(vector,x) for x in vectors)>=.55):
                    vectors.append(vector);state['message']=f'Voix {i+1}/3';break
            else:
                await local.say('Les échantillons ne sont pas assez fiables. Profil non enregistré. Tu peux recommencer en disant '+c['wake_phrase']+'.')
                return 'invité'
        # Avoid registering another existing voice under a different name.
        if any(identify(c['profiles'],v,c['speaker_threshold'],c.get('speaker_margin',.10)) not in ('invité',name) for v in vectors):
            await local.say('Cette voix ressemble à un autre profil. Je préfère ne pas créer de doublon.')
            return 'invité'
        with store.lock:
            if not target and matching_name(c['profiles'],name):return 'invité'
            if target and name not in c['profiles']:return 'invité'
            p=c['profiles'].setdefault(name,{'style':'','tone':'','preferences':''})
            c['speaker_guard']=True
            p['voiceprints']=vectors;p['voice_consent']=True;p['enrolled_at']=time.time()
            store.save()
        log.info('Profil vocal enregistré avec trois échantillons')
        await local.say(phrases['saved'])
        return name
    finally:
        state['onboarding']=False
        if target:
            with store.lock:
                if c.get('enroll_profile')==target:c['enroll_profile']='';store.save()


async def enroll_group(local,initial):
    """Fast registration during a shared subject, with explicit consent and two matching samples.
    The original request is kept by the caller and resumed after onboarding.
    """
    store=local.store;c=store.config;state=local.state
    first=voice_vector(initial)
    if first is None:return 'invité'
    known=identify(c['profiles'],first,c['speaker_threshold'],c.get('speaker_margin',.10))
    if known!='invité':return await already_known(local,known)
    state['onboarding']=True
    try:
        answer=await ask(local,'Je ne connais pas encore ta voix. Quel est ton prénom ?')
        name=extract_name(answer.get('text',''))
        if not name:return 'invité'
        if matching_name(c['profiles'],name):
            await local.say('Ce prénom est déjà utilisé. Pour ne pas confondre deux personnes, tu peux rester en invité et choisir un autre profil dans K1.')
            return 'invité'
        answer=await ask(local,'Enchanté '+name+'. Acceptes-tu que je garde localement ton prénom, ta voix et tes échanges personnels pour te reconnaître ? Les paroles de la discussion sont envoyées à Gemini sous forme de texte. Dis oui ou non.')
        if not consent(answer.get('text','')):
            await local.say('D’accord, on continue ensemble sans inscription.')
            return 'invité'
        second=voice_vector(answer)
        if second is None or cosine(first,second)<.62:
            answer=await ask(local,'Une dernière chose : raconte-moi en une phrase assez longue ce que tu penses du sujet dont on parle.')
            second=voice_vector(answer)
        if second is None or cosine(first,second)<.62:
            await local.say('Je ne suis pas sûr de reconnaître ta voix. Continuons en invité, tu pourras terminer ton inscription depuis K1.')
            return 'invité'
        if identify(c['profiles'],second,c['speaker_threshold'],c.get('speaker_margin',.10))!='invité':
            await local.say('Cette voix ressemble à un profil existant ; je ne crée pas de doublon.')
            return 'invité'
        with store.lock:
            if matching_name(c['profiles'],name):return 'invité'
            c['speaker_guard']=True
            c['profiles'][name]={'style':'','tone':'','preferences':'','personality':{},
                'voiceprints':[first,second],'voice_consent':True,'enrolled_at':time.time(),
                'enrollment_method':'group','last_seen':time.time()}
            store.save()
        await local.say('Bienvenue '+name+' ! On reprend la discussion.')
        return name
    finally:state['onboarding']=False
