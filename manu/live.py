import asyncio, json, base64, time, urllib.parse, logging
from .core import KeyPool, shared_pool
from .endpoint import CUE, Endpoint, split_cue, clean_reply, ReplyCue, direct_cue
from .barge import Interruption
from . import internet, priority, languages, youtube
from datetime import datetime
from zoneinfo import ZoneInfo
from .radio import control
from .local import Speech, Local, open_mic, terminate, matches, normalize, MEDIA_TOOL
from .styles import direction
from .personality import effective, custom, has_style
from .playback import Playback
from .audio import normalize_audio
from .alarms import ALARM_TOOL
from .face import FACE_TOOL, expression
from .memory import MEMORY_TOOL
from .reliability import Calls, classify, retry_delay
from .turns import route, Metrics, text_turn, note_speaker
from .enrollment import enroll, enroll_group
from .room import Room
from .local import local_answer, wants_enrollment
from .voice import phrases, greeting
log=logging.getLogger('manu')
VOLUME_TOOL={'name':'manu_voice_volume',
    'description':'Règle le volume de la voix de MANU à la demande explicite de la personne. Donne soit level pour une valeur absolue soit delta pour une variation signée de 10 points par défaut.',
    'parameters':{'type':'OBJECT','properties':{'level':{'type':'INTEGER'},'delta':{'type':'INTEGER'}}}}


async def drain_duplex(player,ws,inbox):
    """Keep receiving interruptions while the last buffered audio is playing."""
    finish=asyncio.create_task(player.finish())
    read=None
    try:
        while not finish.done() and len(inbox)<8:
            read=asyncio.create_task(ws.recv())
            done,_=await asyncio.wait((read,finish),return_when=asyncio.FIRST_COMPLETED)
            if read not in done:break
            try:message=json.loads(read.result())
            except Exception:
                await finish
                raise
            inbox.append(message)
            content=message.get('serverContent',{})
            if content.get('interrupted') or content.get('modelTurn') or content.get('inputTranscription',{}).get('text'):
                if not finish.done():return False
        await finish
        return True
    finally:
        tasks=[finish] if read is None else [finish,read]
        for task in tasks:task.cancel()
        await asyncio.gather(*tasks,return_exceptions=True)


PROFILE_TOOL={
    'name':'manu_profile',
    'description':('Démarre la vérification locale de la voix et, si nécessaire, un apprentissage guidé. '
                   'Uniquement si la personne demande explicitement de créer son propre profil ou d’apprendre sa voix. '
                   'Ne jamais fournir de prénom, accorder de consentement ou promettre une identification.'),
    'parameters':{'type':'OBJECT','properties':{'action':{'type':'STRING','enum':['enroll']}},'required':['action']}
}


class Live:
    def __init__(self,store,state):self.store=store; self.state=state; self.pool=None;self.resume=None;self.monitor=None
    async def run(self):
        self.pool=shared_pool(self.state,self.store.config['keys']); c=self.store.config; local=Local(self.store,self.state)
        metrics=self.state.setdefault('metrics',Metrics())
        try:
            while True:
                await self.release_resume()
                await self.stop_monitor()
                try:
                    self.state['conversation_active']=False;self.state.pop('greet_on_connect',None);self.state.pop('speaker_handoff',None);self.state.pop('room',None);self.state.pop('spoken_language',None);profile=await local.wait()
                except asyncio.CancelledError:raise
                except Exception as exc:
                    self.state['face']='error';self.state['message']='Micro ou modèles locaux indisponibles';log.warning('Micro ou Vosk indisponible (%s)',type(exc).__name__);await asyncio.sleep(10);continue
                self.state['profile']=profile;local.local_profile=profile;self.state['conversation_active']=True;self.calls=Calls();network_attempts=0;self.unknown_until=0.
                room=Room(c.get('group_context',True) and c.get('speaker_guard',True),c.get('group_turn_limit',24));self.state['room']=room
                if profile!='invité' or self.state.get('pending_prompt'):room.join(profile)
                await asyncio.to_thread(self.store.mark_seen,profile)
                while True:
                    key=self.pool.choose()
                    if not key:
                        await self.release_resume()
                        request=self.state.pop('pending_prompt','')
                        local.local_until=0
                        if not c.get('keys') and youtube.request(request) is not None:
                            await local.music.command(request)
                            break
                        await local.say(local_answer(request,c['name']) if not c.get('keys') else phrases['lost'])
                        break
                    try:
                        if not self.monitor and self.state.get('request_stop') and isinstance(local.speech,Speech):
                            phrase=c.get('stop_phrase',priority.DEFAULT)
                            engine=await asyncio.to_thread(priority.recognizer,local.speech,phrase,c['name'],c['wake_phrase'])
                            self.monitor=priority.Monitor(await open_mic(c),engine,phrase,self.state,c['name'])
                        result=await self.session(key,profile,local)
                        if result=='interrupt':
                            network_attempts=0
                            continue
                        if result in ('sleep','music','muted','alarm'):break
                        if result=='switch':
                            handoff=self.state.pop('speaker_handoff',None)
                            if not handoff:break
                            profile=handoff['profile']
                            enrolling=(handoff['kind']=='enroll' or
                                       (handoff['kind']=='unknown' and wants_enrollment(handoff['text'])))
                            if enrolling and not c.get('auto_enroll',True):break
                            if enrolling:
                                await self.stop_monitor()
                                self.state.pop('pending_prompt',None)
                                self.state.pop('greet_on_connect',None)
                                local.local_profile='invité'
                                quick=(handoff['kind']=='unknown' and room.enabled and room.group
                                       and c.get('quick_group_enroll',True))
                                profile=await (enroll_group if quick else enroll)(local,handoff['sample'])
                                if profile=='invité':
                                    self.unknown_until=time.monotonic()+120
                                    break
                                note_speaker(self.state,c,handoff['sample'],profile)
                                if not room.enabled or room.participants==['invité']:
                                    room=Room(c.get('group_context',True) and c.get('speaker_guard',True),c.get('group_turn_limit',24))
                                    self.state['room']=room
                                handoff['text']=''
                            if room.join(profile) or not room.enabled:await asyncio.to_thread(self.store.mark_seen,profile)
                            self.state['profile']=profile;local.local_profile=profile;self.state['pending_prompt']=handoff['text']
                            self.calls=Calls();metrics.switches+=1;network_attempts=0
                            continue
                        if result!='reconnect':await asyncio.sleep(.15)
                    except asyncio.CancelledError:raise
                    except Exception as e:
                        failure=classify(e)
                        if failure=='quota':self.pool.quota(key,retry_delay(e))
                        elif failure=='auth':self.pool.disable(key)
                        elif failure=='network' and network_attempts<2 and not self.state.get('alarm_active'):
                            network_attempts+=1
                            self.state['face']='think'
                            self.state['message']='Reconnexion réseau'
                            if not self.pool.rotate(key):await asyncio.sleep(.4*network_attempts)
                            continue
                        else:
                            await self.release_resume()
                            self.state.pop('pending_prompt',None)
                            self.state['face']='error';self.state['message']='Connexion à rétablir';log.warning('Échec session (%s)',type(e).__name__);local.local_until=0;await local.say(phrases['lost']);break
                        self.state['face']='think';self.state['message']='Reconnexion';await asyncio.sleep(0)
        finally:
            await self.release_resume()
            await self.stop_monitor()
            self.state['conversation_active']=False;self.state.pop('room',None);await local.music.stop()

    async def stop_monitor(self):
        if self.monitor:
            await self.monitor.close()
            self.monitor=None

    async def release_resume(self):
        if self.resume:
            mic,_=self.resume
            self.resume=None
            if mic is not self.monitor:await terminate(mic)

    async def session(self,key,profile,local):
        initial=self.state.get('pending_prompt','')
        if priority.matches_stop(initial,self.store.config.get('stop_phrase',priority.DEFAULT),self.store.config['name']):
            self.state.pop('pending_prompt',None)
            if self.state.get('request_stop'):self.state['request_stop']()
            return 'sleep'
        if initial:self.state['pending_prompt']=initial=split_cue(initial)[0]
        target=languages.request(initial)
        if target:self.state['spoken_language']=target
        action=await local.music.command(initial) if initial and not target and not control(normalize(initial)) else None
        if action=='youtube_error':
            self.state['pending_prompt']='Dis uniquement ceci et attends la réponse sans appeler d’outil. '+local.music.youtube_error
        if action=='propose':
            self.state['pending_prompt']='Dis seulement cette proposition, attends la réponse sans lancer de radio. '+local.music.suggest()
        if action=='playing':
            self.state.pop('pending_prompt',None)
            return 'music'
        c=self.store.config; self.state['face']='listen' if self.resume else 'think';guard=c.get('speaker_guard',True);metrics=self.state.setdefault('metrics',Metrics())
        url='wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent?'+urllib.parse.urlencode({'key':key})
        room=self.state.get('room');group=bool(room and room.group)
        prompt=await asyncio.to_thread(self.store.prompt,profile,not group,live=True)
        prompt+=' Ne propose pas de minuteur, de réveil ou de création de profil spontanément. Va droit au but.'
        prompt+=" Tu peux régler le volume de ta voix. À la demande explicite, appelle manu_voice_volume puis confirme le niveau retourné. Si le réglage est déjà fait, confirme simplement sans rappeler cet outil. Pour une radio sans critères, lance Chante France. Pour toute autre demande de radio mondiale, appelle manu_media play avec les critères exacts countrycode, tag, language ou name. Ne demande pas de nom de station si un style ou un pays suffit. Respecte les pays et les langues comme deux critères distincts. Respecte la langue et le ton demandés. Sois précis et respecte la longueur choisie."
        prompt+=(' Pour écouter un morceau précis sur YouTube, appelle directement manu_media avec action play, '
                 'source youtube et query contenant seulement le titre et si possible l’artiste et la version. '
                 'Pour un titre et un artiste précis sans source indiquée, préfère YouTube sauf demande de radio ou de fichier local. '
                 'Corrige les erreurs phonétiques évidentes de transcription. Si le morceau manque, demande son titre. '
                 'Ne lance ni radio ni recherche web à la place. Une lecture en attente ne doit pas être annoncée comme réussie.')
        if room and room.enabled:prompt+=room.prompt()
        if group:prompt+='\nDiscussion collective : aucune recherche dans les souvenirs privés. Seules les paroles de ce fil commun sont disponibles ; ne prétends pas connaître le passé individuel.'
        if c.get('free_search',True):
            prompt+=internet.RULES
            prompt+=' Date locale '+datetime.now(ZoneInfo(c['timezone'])).isoformat(timespec='minutes')
            if c.get('weather_city'):prompt+=' Ville météo par défaut '+str(c['weather_city'])[:80]
        style=effective(c,profile)
        if self.state.get('spoken_language'):style['language']=self.state['spoken_language']
        prompt+='\n'+direction(style,has_style(c,profile))+'\n'+languages.RULES
        if self.state.get('spoken_language'):
            prompt+=' Langue active de la conversation : '+style['language']+'.'
        prompt+=custom(c,profile)
        if profile=='invité':
            prompt+=('\nLe micro n’a identifié aucun profil avec certitude. Ne devine jamais le prénom '
                     'à partir du contexte et ne prétends pas avoir reconnu la voix. Si on te demande '
                     'qui parle, précise que le profil invité est actif et propose une phrase plus longue.'
                     if guard else '\nAudio direct. L’identification est inactive. Ne prétends pas avoir reconnu la voix.')
        else:
            prompt+='\nSi on te demande quelle voix tu reconnais, indique uniquement le profil actif, '+profile+'.'
        if c.get('auto_enroll',True):
            prompt+=(' Le mode invité autorise la création d’un profil. Pour une demande explicite '
                     'd’apprentissage de la voix ou de création du profil de la personne qui parle, '
                     'appelle manu_profile avec action enroll. La carte vérifie la voix et demande l’accord oral. '
                     'Ne déduis aucun accord. Pour réapprendre une voix existante, indique K1 puis Profils.')
        else:
            prompt+=' L’apprentissage vocal par commande est désactivé. Pour enregistrer une voix, utilise K1 puis Profils.'
        # Last, after all examples and memories. Do not model a literal cue.
        prompt+=('\nLa longueur et la fin demandées par la personne priment sur le style par défaut. '
                 'Achève ta dernière phrase naturellement, puis garde le silence. '
                 'Le passage de parole est automatique. Ne prononce aucun marqueur de fin, '
                 'ne répète pas les commandes vocales de la personne et ne lui ordonne pas de prendre la parole.')
        setup={'model':'models/'+c['model'].removeprefix('models/'), 'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':c['profiles'].get(profile,{}).get('voice') or c['voice']}}}},'systemInstruction':{'parts':[{'text':prompt}]},'inputAudioTranscription':{},'outputAudioTranscription':{}}
        if not guard:
            setup['realtimeInputConfig']={'automaticActivityDetection':{
                'endOfSpeechSensitivity':'END_SENSITIVITY_LOW','silenceDurationMs':1500}}
        setup['tools']=[{'functionDeclarations':[ALARM_TOOL,FACE_TOOL,MEDIA_TOOL,VOLUME_TOOL]+([] if group else [MEMORY_TOOL])}]
        if c.get('auto_enroll',True):setup['tools'][0]['functionDeclarations'].append(PROFILE_TOOL)
        if c.get('free_search',True):setup['tools'][0]['functionDeclarations'].append(internet.TOOL)
        if c['search']:setup['tools'].append({'googleSearch':{}})
        import websockets
        async with websockets.connect(url,open_timeout=12,close_timeout=1,max_size=4*1024*1024) as ws:
            await ws.send(json.dumps({'setup':setup})); ack=json.loads(await asyncio.wait_for(ws.recv(),20))
            if 'setupComplete' not in ack:raise RuntimeError('Setup rejected '+str(ack.get('error',{})))
            # Keep backoff until a complete turn succeeds, not merely a handshake.
            self.state['face']='muted' if self.state.get('muted') else 'think'; self.state['message']='En ligne'
            pending=self.state.get('pending_prompt')
            if pending:
                metrics.begin();await ws.send(json.dumps(text_turn(pending)))
            endpoint=Endpoint(conversational=guard)
            recognizer=await asyncio.to_thread(local.speech.recognizer if guard else lambda: local.speech.sleep_recognizer(c['sleep_phrase']))
            if self.state.pop('greet_on_connect',False) and not pending:
                await local.say(greeting(c,profile,self.state))
            if self.resume:
                mic,lead=self.resume
                self.resume=None
            else:
                mic=self.monitor or await open_mic(c)
                if self.monitor:self.monitor.discard()
                lead=()
            cut=False
            self.state['face']='muted' if self.state.get('muted') else 'think' if pending else 'listen'
            self.state.pop('pending_prompt',None)
            replay=pending or None
            reconnect=False
            player=None; user=[pending] if pending else []; bot=[]; last_activity=time.monotonic(); speaking=False; after_turn=None; audio_played=False; queued_music=None; waiting_since=time.monotonic() if pending else 0.; tool_busy=False
            def request_text():
                # Direct-mode transcripts are fragments, sometimes half a word.
                return ' '.join(user) if guard else split_cue(''.join(user))[0]
            async def persist(completed=False):
                u=request_text()
                b=clean_reply(''.join(bot),u)
                user.clear();bot.clear()
                if not u and not b:return
                if room:room.add(profile,u,b,completed)
                def write():
                    self.store.add(profile,'utilisateur',u);self.store.remember(profile,u)
                    # Do not copy collective replies about other participants into private histories.
                    if not group:self.store.add(profile,'Manu',b)
                job=asyncio.create_task(asyncio.to_thread(write))
                try:
                    await asyncio.shield(job)
                except asyncio.CancelledError:
                    # SQLite must finish before profile changes or shutdown.
                    await job
                    raise
            async def stop_player(drain=False):
                nonlocal player
                if player:
                    if drain:await player.finish()
                    else:await player.close()
                    player=None
            buffered=guard and isinstance(local.speech,Speech)
            if buffered and hasattr(local.speech,'cls'):
                endpoint.cue=await asyncio.to_thread(ReplyCue,local.speech,priority.stop_phrases(c['stop_phrase'],c['name']))
            frames=asyncio.Queue(maxsize=300)
            newest_voice=0
            for block in lead:frames.put_nowait((0,block))
            barge=Interruption() if buffered else None
            meter=Endpoint(conversational=True)
            cue_frames=0
            async def capture():
                nonlocal last_activity,cut,replay,newest_voice
                sequence=0
                busy=False
                while True:
                    pcm=await asyncio.wait_for(mic.stdout.readexactly(3200),5)
                    if self.state.get('muted'):return 'muted'
                    if self.state.get('alarm_active'):return 'alarm'
                    if waiting_since or speaking or tool_busy:
                        if not busy:
                            meter.reset()
                            while not frames.empty():frames.get_nowait()
                            busy=True
                        if frames.empty():frames.put_nowait((sequence,None))
                        if (not speaking or player is not None) and barge.check(pcm,speaking):
                            log.info('Interruption vocale pendant %s','lecture' if speaking else 'réflexion')
                            cut=True
                            replay=None
                            bot.clear()
                            self.state['face']='listen'
                            return 'interrupt'
                        continue
                    if busy:
                        barge.clear()
                        busy=False
                    sequence+=1
                    meter.accept(normalize_audio(pcm,c))
                    if meter.active:
                        last_activity=time.monotonic()
                        if meter.quiet>=meter.delay():
                            # Only the transcript endpoint can commit the turn.
                            meter.reset()
                        elif not meter.quiet:
                            if meter.voiced_frames>=2:newest_voice=sequence
                            self.state['face']='listen'
                    if frames.full():
                        raise TimeoutError('Retard de transcription')
                    frames.put_nowait((sequence,pcm))

            async def record():
                nonlocal last_activity,waiting_since,replay,cue_frames
                blocked=False
                deferred=None
                while True:
                    if self.state.get('alarm_active'):return 'alarm'
                    if self.state.get('muted'):return 'muted'
                    timeout=c.get('response_timeout',45)
                    if waiting_since and not speaking and time.monotonic()-waiting_since>timeout:raise TimeoutError('Réponse Gemini absente')
                    if speaking and player and time.monotonic()-max(last_activity,player.progress)>timeout:
                        raise TimeoutError('Flux vocal interrompu')
                    if not speaking and not waiting_since and time.monotonic()-last_activity>c['idle_seconds']:return 'sleep'
                    if buffered:
                        sequence,chunk=await frames.get()
                    else:
                        chunk=await asyncio.wait_for(mic.stdout.readexactly(3200),5)
                    if self.state.get('alarm_active'):return 'alarm'
                    if self.state.get('muted'):return 'muted'
                    if chunk is None or tool_busy or ((speaking or waiting_since) and (guard or not c.get('full_duplex'))):
                        if not blocked:
                            recognizer.Reset()
                            endpoint.reset()
                            if not guard:meter.reset()
                            blocked=True
                        # A buffered read may complete without yielding to receive().
                        await asyncio.sleep(0)
                        continue
                    blocked=False
                    chunk=normalize_audio(chunk,c)
                    if not guard:
                        meter.accept(chunk)
                        if meter.active and not meter.quiet:last_activity=time.monotonic()
                        if meter.quiet>15:meter.reset()
                        if cue_frames:
                            # A transcript fragment can be the start of a longer
                            # instruction. Only commit after two quiet mic blocks.
                            if speaking or waiting_since or meter.resume_block is not None or (meter.active and not meter.quiet):
                                cue_frames=0
                            else:
                                cue_frames-=1
                                if not cue_frames:
                                    waiting_since=time.monotonic()
                                    self.state['face']='think'
                                    await ws.send(json.dumps({'realtimeInput':{'audioStreamEnd':True}}))
                                    continue
                        await ws.send(json.dumps({'realtimeInput':{'audio':{'data':base64.b64encode(chunk).decode(),'mimeType':'audio/pcm;rate=16000'}}}))
                    if buffered:
                        result=await asyncio.to_thread(endpoint.decode,recognizer,chunk)
                        if endpoint.active:last_activity=time.monotonic()
                    else:
                        result=await asyncio.to_thread(local.speech.feed,recognizer,chunk)
                    if self.state.get('muted'):return 'muted'
                    if self.state.get('alarm_active'):return 'alarm'
                    if speaking and guard:continue
                    if result:
                        text,forced=split_cue(result.get('text',''))
                        result['forced']=forced or result.get('forced',False)
                        result['text']=text
                        if not text and not waiting_since:self.state['face']='listen'
                        if text:last_activity=time.monotonic()
                        if priority.matches_stop(text,c.get('stop_phrase',priority.DEFAULT),c['name']):
                            if self.state.get('request_stop'):self.state['request_stop']()
                            return 'sleep'
                        if matches(text,c['sleep_phrase']):return 'sleep'
                        if (not guard and forced and not speaking and not waiting_since
                                and not tool_busy and meter.quiet>=2 and meter.voiced_frames>=7):
                            # A local final result follows a pause. Signal the end
                            # without resending the question via a second channel.
                            words=result.get('result') or []
                            last=words[-1] if words else {}
                            if (direct_cue(last) and not
                                    (CUE.search(''.join(user)) and not split_cue(''.join(user))[1])):
                                cue_frames=0
                                waiting_since=time.monotonic()
                                self.state['face']='think'
                                await ws.send(json.dumps({'realtimeInput':{'audioStreamEnd':True}}))
                                continue
                        if guard:
                            # Do not trigger device actions from an incomplete clause.
                            continuing=deferred or (buffered and newest_voice>sequence)
                            if not continuing and youtube.request(text) is not None:self.state['face']='think'
                            action=None if continuing or languages.request(text) else await local.music.command(text)
                            if action=='playing':return 'music'
                            if action in ('propose','declined','youtube_error'):
                                if action=='youtube_error':question=local.music.youtube_error
                                elif action=='propose':question=local.music.suggest()
                                else:question='D’accord, on laisse tomber.'
                                waiting_since=time.monotonic()
                                self.state['face']='think'
                                await ws.send(json.dumps(text_turn('Dis seulement ceci sans appeler d’outil et attends ma réponse. '+question)))
                                continue
                            if action=='voice':
                                notice=f"Volume vocal déjà réglé à {c['volume']} %. Confirme uniquement le niveau obtenu."
                                replay=notice
                                metrics.begin()
                                waiting_since=time.monotonic()
                                self.state['face']='think'
                                await ws.send(json.dumps(text_turn(notice)))
                                continue
                            if action=='adjusted':
                                if (control(normalize(text)) or (None,))[0]=='register':
                                    self.state.pop('spoken_language',None)
                                self.state['pending_prompt']='Confirme en quelques mots ce réglage appliqué : '+text
                                return 'reconnect'
                            d=route(c['profiles'],profile,result,c['speaker_threshold'],c.get('speaker_margin',.10),c['sleep_phrase'])
                            if d.kind=='sleep':return 'sleep'
                            if d.kind!='ignore':note_speaker(self.state,c,result,d.profile)
                            if wants_enrollment(text) and c.get('auto_enroll',True) and (d.kind!='unknown' or not result.get('spk')):
                                self.state['speaker_handoff']={'kind':'enroll','profile':d.profile,'sample':result}
                                return 'switch'
                            if deferred and d.kind=='send' and d.profile==deferred.profile:
                                d=type(d)('send',d.profile,deferred.text+' '+d.text)
                            if deferred and d.kind=='ignore':d=deferred
                            deferred=None
                            if d.kind=='send' and buffered and newest_voice>sequence and not result.get('forced'):
                                deferred=d
                                continue
                            if d.kind=='unknown' and profile=='invité' and (not wants_enrollment(text) or not c.get('auto_enroll',True) or time.monotonic()<getattr(self,'unknown_until',0)):
                                d=type(d)('send','invité',d.text)
                            if d.kind in ('switch','unknown'):
                                self.state['speaker_handoff']={'kind':d.kind,'profile':d.profile,'text':d.text,'sample':result}
                                return 'switch'
                            if d.kind=='send':
                                target=languages.request(d.text)
                                if target:self.state['spoken_language']=target
                                replay=d.text
                                user.append(d.text);metrics.begin();waiting_since=time.monotonic();self.state['face']='think'
                                await ws.send(json.dumps(text_turn(d.text)))
            async def receive():
                nonlocal cue_frames
                nonlocal player,last_activity,speaking,after_turn,audio_played,queued_music,waiting_since,tool_busy,replay
                searches=0
                awaiting_ack=False
                inbox=[]
                queued_id=None
                enrollment_id=None
                handled=False
                while True:
                    try:
                        msg=inbox.pop(0) if inbox else json.loads(await ws.recv())
                        s=msg.get('serverContent',{})
                        if msg.get('error'):raise RuntimeError(str(msg['error']))
                    except Exception:
                        # The peer can close after its last packet, before turnComplete.
                        # Keep the received audio. K3/stop still cancels this await.
                        try:await stop_player(drain=True)
                        except Exception as exc:log.warning('Fin de lecture ALSA impossible (%s)',type(exc).__name__)
                        raise
                    if msg.get('toolCall') or msg.get('toolCallCancellation'):handled=True
                    if enrollment_id is not None and enrollment_id in msg.get('toolCallCancellation',{}).get('ids',[]):
                        enrollment_id=None
                    if queued_id and queued_id in msg.get('toolCallCancellation',{}).get('ids',[]):
                        queued_music=queued_id=None
                    if 'goAway' in msg:
                        # This is advance notice, not an instruction to cut a turn.
                        if not (speaking or waiting_since or s):return 'reconnect'
                        after_turn='reconnect'
                    # Gemini can finish generating minutes before turnComplete.
                    # Finish on generationComplete and our real ALSA drain. A late
                    # server acknowledgement must not consume the next user's text.
                    if s.get('modelTurn') or s.get('outputTranscription') or msg.get('toolCall'):
                        awaiting_ack=False
                    if awaiting_ack:
                        if s.pop('turnComplete',False):awaiting_ack=False
                        s.pop('interrupted',None)
                        s.pop('generationComplete',None)
                    completed=bool((s.get('generationComplete') or s.get('turnComplete')) and not s.get('interrupted'))
                    if s.get('modelTurn'):
                        last_activity=time.monotonic()
                        if not speaking:self.state['face']='think'
                    # Never replay a turn after an action, audible output or cancellation.
                    if msg.get('toolCall') or s.get('interrupted') or completed:
                        replay=None
                    if msg.get('toolCall'):
                        self.state['face']='think';tool_busy=True;responses=[]
                        for call in msg['toolCall'].get('functionCalls',[]):
                            async def dispatch(name,args):
                                nonlocal after_turn,queued_music,queued_id,enrollment_id,searches
                                if name=='manu_recherche':
                                    searches+=1
                                    if searches>4:return {'ok':False,'message':'Limite atteinte, résume les éléments déjà vérifiés.'}
                                    return await internet.research(args,c)
                                if searches and name not in ('manu_expression',):
                                    return {'ok':False,'message':'Demande une nouvelle confirmation avant une action après la recherche.'}
                                if name=='manu_profile':
                                    if not c.get('auto_enroll',True) or args!={'action':'enroll'}:
                                        return {'ok':False,'message':'Utilise K1 puis Profils.'}
                                    # The model can only request the local dialogue. It
                                    # cannot choose an existing person or grant consent.
                                    enrollment_id=call.get('id') or ''
                                    queued_music=queued_id=None
                                    return {'ok':True,'pending':True,'message':'Annonce brièvement la vérification. La carte prend le relais.'}
                                if name=='manu_voice_volume':
                                    if ('level' in args)==('delta' in args):return {'ok':False}
                                    return await local.music.voice_volume(args.get('level',args.get('delta')),'level' in args)
                                if name=='manu_alarm':return local.alarms.act(profile,args)
                                if name=='manu_expression':return expression(self.state,args.get('expression'))
                                if name=='manu_memory':
                                    if group:return {'ok':False,'message':'Mémoire privée indisponible pendant une discussion collective.'}
                                    return await asyncio.to_thread(self.store.memory.act,profile,args)
                                if name=='manu_media':
                                    if args.get('action')=='play':
                                        queued_music=dict(args)
                                        term=youtube.request(request_text())
                                        if term is not None and args.get('source')!='youtube':
                                            queued_music={'action':'play','source':'youtube','query':term}
                                        queued_id=call.get('id')
                                        return {'ok':True,'pending':True,'message':'Lecture demandée, vérification après la réponse vocale. Ne dis pas qu’elle a déjà démarré.'}
                                    if args.get('action')=='stop':queued_music=queued_id=None
                                    return await local.music.act(args)
                                return {'ok':False,'message':'Action inconnue.'}
                            if not hasattr(self,'calls'):self.calls=Calls()
                            response=await self.calls.run(call,dispatch)
                            responses.append({'id':call.get('id'),'name':call.get('name'),'response':response})
                        if responses:await ws.send(json.dumps({'toolResponse':{'functionResponses':responses}}))
                        tool_busy=False
                    if not guard and s.get('inputTranscription',{}).get('text'):
                        part=s['inputTranscription']['text']
                        # A separate, single-word transcript may omit its leading
                        # space. Keep ordinary subword fragments joined as-is.
                        if user and user[-1][-1].isalnum() and CUE.fullmatch(part):
                            part=' '+part
                        user.append(part); last_activity=time.monotonic()
                        if priority.matches_stop(''.join(user),c.get('stop_phrase',priority.DEFAULT),c['name']):
                            if self.state.get('request_stop'):self.state['request_stop']()
                            return 'sleep'
                        request,forced=split_cue(''.join(user))
                        if c.get('auto_enroll',True) and wants_enrollment(request):
                            self.state['speaker_handoff']={'kind':'enroll','profile':'invité','sample':{}}
                            return 'switch'
                        event=control(normalize(request))
                        if not speaking and event and event[0] not in ('step','volume','voice_step','voice_volume','language'):
                            if await local.music.adjust(request)=='adjusted':
                                self.state['pending_prompt']='Confirme brièvement le nouveau réglage.'
                                return 'reconnect'
                        cue_frames=2 if request and forced and not speaking and not waiting_since else 0
                        if cue_frames:meter.reset()
                    if s.get('outputTranscription',{}).get('text'):
                        text=s['outputTranscription']['text'];bot.append(text); last_activity=time.monotonic()
                        t=normalize(''.join(bot))
                        self.state['emotion']='happy' if any(w in t.split() for w in ('super','bravo','genial','excellent')) else 'soft' if any(w in t for w in ('desole','courage','triste')) else 'surprise' if any(w in t.split() for w in ('incroyable','waouh')) else 'normal'
                    if s.get('interrupted'):
                        waiting_since=0.;await stop_player(); speaking=False; self.state['face']='listen'
                    for part in ([] if s.get('interrupted') else s.get('modelTurn',{}).get('parts',[])):
                        data=part.get('inlineData',{})
                        if data.get('data') and data.get('mimeType','').startswith('audio/'):
                            raw=base64.b64decode(data['data'])
                            if not raw or len(raw)%2:continue
                            replay=None
                            metrics.first_audio()
                            speaking=True; audio_played=True; last_activity=time.monotonic()
                            if player is None:
                                if not guard:
                                    target=languages.request(request_text())
                                    if target:self.state['spoken_language']=target
                                player=Playback(c,self.state,profile,barge=barge,language=self.state.get('spoken_language'))
                                await player.start()
                            await player.feed(raw)
                    if completed or s.get('interrupted'):
                        awaiting_ack=not s.get('turnComplete')
                        cue_frames=0
                        searches=0
                        if completed and self.pool:self.pool.healthy(key)
                        # Direct audio sometimes yields just an acknowledgement. Only
                        # act on an explicit play request, never revive a cancelled tool.
                        if completed and not guard and not handled and not queued_music:
                            term=youtube.request(request_text())
                            if term is not None:
                                queued_music={'action':'play','source':'youtube','query':term}
                        handled=False
                        # Some Live turns deliver transcription without PCM. Use local voice only if no audio was received.
                        fallback=clean_reply(''.join(bot),request_text()) if completed and not audio_played else ''
                        if s.get('interrupted'):bot.clear()
                        if player and not guard and c.get('full_duplex'):
                            if not await drain_duplex(player,ws,inbox):
                                completed=False
                                queued_music=None
                                bot.clear()
                            await stop_player()
                        else:
                            await stop_player(drain=True)
                        if fallback:
                            speaking=True
                            await local.say(fallback)
                        await persist(completed=completed)
                        audio_played=False
                        if s.get('interrupted'):enrollment_id=None
                        if enrollment_id is not None and completed:
                            self.state['speaker_handoff']={'kind':'enroll','profile':'invité','sample':{}}
                            return 'switch'
                        if queued_music is not None and completed:
                            self.state['face']='think'
                            tool_busy=True
                            try:result=await local.music.act(queued_music)
                            finally:tool_busy=False
                            queued_music=queued_id=None
                            if result.get('playing'):return 'music'
                            speaking=True
                            await local.say(result['message'])
                            speaking=False
                        elif s.get('interrupted'):queued_music=None
                        waiting_since=0.;speaking=False; self.state['face']='listen';self.state['emotion']='normal';last_activity=time.monotonic()
                        if after_turn:return after_turn
            tasks=[asyncio.create_task(record()),asyncio.create_task(receive())]
            if buffered:tasks.append(asyncio.create_task(capture()))
            try:
                done,pending=await asyncio.wait(tasks,return_when=asyncio.FIRST_COMPLETED)
                for t in done:
                    result=t.result()
                    if result:
                        reconnect=result=='reconnect'
                        return result
            except Exception:
                reconnect=True
                raise
            finally:
                for t in tasks:t.cancel()
                await asyncio.gather(*tasks,return_exceptions=True)
                await stop_player()
                if cut:
                    self.resume=(mic,tuple(barge.recent))
                elif mic is not self.monitor:
                    await terminate(mic)
                if barge:barge.close()
                for gate in (meter,endpoint):
                    if gate.detector:gate.detector.close()
                if reconnect and replay:
                    # Only complete text turns are transferable. Keep partial audio private.
                    self.state['pending_prompt']=replay
                else:
                    await persist()
