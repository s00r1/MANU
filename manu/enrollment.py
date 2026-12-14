"""Local, opt-in enrolment. Unknown voices never inherit another person's memory."""
import asyncio,re,math,time
from .local import normalize,cosine,identify,open_mic,terminate
from .audio import normalize_audio

QUESTIONS=(
    'Pour commencer, raconte-moi en quelques phrases ce que tu aimes faire pendant ton temps libre.',
    'Décris-moi un plat, un film ou une musique que tu apprécies, avec quelques détails.',
    'Pour finir, raconte-moi comment se déroule une journée habituelle pour toi.'
)
def extract_name(text):
    text=str(text).strip().lower()
    text=re.sub(r"^(?:je m['’ ]appelle|mon nom est|moi c['’ ]est|c['’ ]est|je suis)\s*",'',text,flags=re.I)
    text=re.sub(r"^[\s,.:;!?]+|[\s,.:;!?]+$",'',text)
    if not 1<=len(text)<=60 or not re.fullmatch(r"[a-zà-öø-ÿ]+(?:[ '-][a-zà-öø-ÿ]+){0,3}",text):return ''
    if normalize(text) in ('non','oui','invite','je ne sais pas','pas maintenant','annuler','stop','personne','manu'):return ''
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

async def ask(local,prompt,seconds=25):
    """Stop recording during prompt; capture only the answer locally."""
    local.state['face']='enroll';local.state['message']=prompt
    await local.say(prompt);local.state['face']='enroll'
    r=local.speech.recognizer();mic=await open_mic(local.store.config)
    until=time.monotonic()+seconds
    try:
        while time.monotonic()<until:
            chunk=await asyncio.wait_for(mic.stdout.readexactly(3200),min(5,max(.05,until-time.monotonic())))
            result=await asyncio.to_thread(local.speech.feed,r,normalize_audio(chunk,local.store.config))
            if result and result.get('text','').strip():return result
    except (asyncio.TimeoutError,asyncio.IncompleteReadError):pass
    finally:await terminate(mic)
    return {}

async def enroll(local,initial=None,target=None):
    """Existing names are never overwritten by an unrecognised voice."""
    store=local.store;c=store.config;state=local.state
    state['onboarding']=True
    try:
        first=voice_vector(initial or {})
        known=identify(c['profiles'],first,c['speaker_threshold'])
        if not target and known!='invité':return known
        if not target:
            # Very short wake words do not provide a reliable biometric sample.
            sample=await ask(local,'Bonjour ! Pour savoir à qui je parle, dis-moi ton prénom et une petite phrase.')
            v=voice_vector(sample)
            known=identify(c['profiles'],v,c['speaker_threshold'])
            if known!='invité':return known
            name=extract_name(sample.get('text',''))
            if not name:name=extract_name((await ask(local,'Quel est ton prénom ? Dis seulement ton prénom.')).get('text',''))
            if not name:return 'invité'
            if matching_name(c['profiles'],name):
                await local.say('Ce prénom existe déjà. Je ne peux pas associer cette voix sans vérification. Tu peux continuer en invité ou utiliser les réglages K1.')
                return 'invité'
        else:
            name=target
            if name not in c['profiles'] or name=='invité':return 'invité'
        answer=await ask(local,'Est-ce que tu acceptes que je mémorise localement ton empreinte vocale, ton prénom et tes conversations pour te reconnaître ? Les discussions avec mon intelligence sont envoyées à Gemini. Réponds oui ou non.')
        if not consent(answer.get('text','')):
            await local.say('D’accord, tu peux discuter avec moi en invité, sans inscription.')
            return 'invité'
        vectors=[]
        for i,q in enumerate(QUESTIONS):
            for attempt in range(2):
                result=await ask(local,q if attempt==0 else 'Je n’ai pas assez bien entendu. Réponds à la même question en parlant quelques secondes de plus.')
                vector=voice_vector(result)
                if vector and (not vectors or min(cosine(vector,x) for x in vectors)>=.55):
                    vectors.append(vector);state['message']=f'Voix {i+1}/3';break
            else:
                await local.say('Je n’ai pas pu enregistrer ta voix avec assez de fiabilité. Tu peux réessayer depuis K1.')
                return 'invité'
        # Avoid registering another existing voice under a different name.
        if any(identify(c['profiles'],v,c['speaker_threshold']) not in ('invité',name) for v in vectors):
            await local.say('Cette voix ressemble à un autre profil. Je préfère ne pas créer de doublon.')
            return 'invité'
        with store.lock:
            if not target and matching_name(c['profiles'],name):return 'invité'
            if target and name not in c['profiles']:return 'invité'
            p=c['profiles'].setdefault(name,{'style':'','tone':'','preferences':''})
            p['voiceprints']=vectors;p['voice_consent']=True;p['enrolled_at']=time.time()
            store.save()
        await local.say('Enchanté, '+name+' ! Je me souviendrai de toi.')
        return name
    finally:
        state['onboarding']=False
        if target:
            with store.lock:
                if c.get('enroll_profile')==target:c['enroll_profile']='';store.save()
