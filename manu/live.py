import asyncio, json, base64, time, contextlib, urllib.parse, logging
from .core import KeyPool, shared_pool
from .endpoint import Endpoint, split_cue, ReplyCue
from .barge import Interruption
from . import internet, priority, languages
from datetime import datetime
from zoneinfo import ZoneInfo
from .radio import control
from .local import Speech, Local, open_mic, terminate, matches, normalize, MEDIA_TOOL
from .styles import direction
from .personality import effective
from .tempo import Tempo
from .audio import normalize_audio, output_audio, jack_silence, jack_lead
from .alarms import ALARM_TOOL
from .face import FACE_TOOL, expression
from .memory import MEMORY_TOOL
from .reliability import Calls, classify, retry_delay
from .turns import route, Metrics, text_turn
from .enrollment import enroll, enroll_group
from .room import Room
from .local import local_answer, wants_enrollment
from .voice import phrases, greeting
log=logging.getLogger('manu')
VOLUME_TOOL={'name':'manu_voice_volume',
    'description':'Règle le volume de la voix de MANU à la demande explicite de la personne. Donne soit level pour une valeur absolue soit delta pour une variation signée de 10 points par défaut.',
    'parameters':{'type':'OBJECT','properties':{'level':{'type':'INTEGER'},'delta':{'type':'INTEGER'}}}}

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
                        await local.say(local_answer(request) if not c.get('keys') else phrases['lost'])
                        break
                    try:
                        if not self.monitor and self.state.get('request_stop') and isinstance(local.speech,Speech):
                            phrase=c.get('stop_phrase',priority.DEFAULT)
                            engine=await asyncio.to_thread(priority.recognizer,local.speech,phrase)
                            self.monitor=priority.Monitor(await open_mic(c),engine,phrase,self.state)
                        result=await self.session(key,profile,local)
                        if result=='interrupt':
                            network_attempts=0
                            continue
                        if result in ('sleep','music','muted','alarm'):break
                        if result=='switch':
                            handoff=self.state.pop('speaker_handoff',None)
                            if not handoff:break
                            profile=handoff['profile']
                            if handoff['kind']=='unknown' and wants_enrollment(handoff['text']) and c.get('auto_enroll',True) and time.monotonic()>=self.unknown_until:
                                await self.stop_monitor()
                                profile=await (enroll_group(local,handoff['sample']) if room.enabled and c.get('quick_group_enroll',True) else enroll(local,handoff['sample']))
                                if profile=='invité':self.unknown_until=time.monotonic()+120
                                break
                            if room.join(profile):await asyncio.to_thread(self.store.mark_seen,profile)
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
        if priority.matches_stop(initial,self.store.config.get('stop_phrase',priority.DEFAULT)):
            self.state.pop('pending_prompt',None)
            if self.state.get('request_stop'):self.state['request_stop']()
            return 'sleep'
        if initial:self.state['pending_prompt']=initial=split_cue(initial)[0]
        target=languages.request(initial)
        if target:self.state['spoken_language']=target
        action=await local.music.command(initial) if initial and not target and not control(normalize(initial)) else None
        if action=='propose':
            self.state['pending_prompt']='Dis seulement cette proposition, attends la réponse sans lancer de radio. '+local.music.suggest()
        if action=='playing':
            self.state.pop('pending_prompt',None)
            return 'music'
        c=self.store.config; self.state['face']='listen' if self.resume else 'think';guard=c.get('speaker_guard',True);metrics=self.state.setdefault('metrics',Metrics())
        url='wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent?'+urllib.parse.urlencode({'key':key})
        room=self.state.get('room');group=bool(room and room.group)
        prompt=await asyncio.to_thread(self.store.prompt,profile,not group)
        prompt+=' Ne propose pas de minuteur, de réveil ou de création de profil spontanément. Réponds directement à la demande.'
        prompt+=" Tu peux régler le volume de ta voix. À la demande explicite, appelle manu_voice_volume puis confirme le niveau retourné. Si le réglage est déjà fait, confirme simplement sans rappeler cet outil. Pour une radio sans critères, lance Chante France. Pour toute autre demande de radio mondiale, appelle manu_media play avec les critères exacts countrycode, tag, language ou name. Ne demande pas de nom de station si un style ou un pays suffit. Respecte les pays et les langues comme deux critères distincts. Respecte la langue et le ton demandés. Sois précis et respecte la longueur choisie. Le mot réponds en fin de demande est un signal de fin de parole."
        if room and room.enabled:prompt+=room.prompt()
        if group:prompt+='\nDiscussion collective : aucune recherche dans les souvenirs privés. Seules les paroles de ce fil commun sont disponibles ; ne prétends pas connaître le passé individuel.'
        if c.get('free_search',True):
            prompt+=internet.RULES
            prompt+=' Date locale '+datetime.now(ZoneInfo(c['timezone'])).isoformat(timespec='minutes')
            if c.get('weather_city'):prompt+=' Ville météo par défaut '+str(c['weather_city'])[:80]
        style=effective(c,profile)
        if self.state.get('spoken_language'):style['language']=self.state['spoken_language']
        prompt+='\n'+direction(style)+'\n'+languages.RULES
        if self.state.get('spoken_language'):
            prompt+=' Langue active de la conversation : '+style['language']+'.'
        setup={'model':'models/'+c['model'].removeprefix('models/'), 'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':c['profiles'].get(profile,{}).get('voice') or c['voice']}}}},'systemInstruction':{'parts':[{'text':prompt}]},'inputAudioTranscription':{},'outputAudioTranscription':{}}
        if not guard:
            setup['realtimeInputConfig']={'automaticActivityDetection':{
                'endOfSpeechSensitivity':'END_SENSITIVITY_LOW','silenceDurationMs':1500}}
        setup['tools']=[{'functionDeclarations':[ALARM_TOOL,FACE_TOOL,MEDIA_TOOL,VOLUME_TOOL]+([] if group else [MEMORY_TOOL])}]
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
            async def persist(completed=False):
                u=' '.join(user);b=''.join(bot);user.clear();bot.clear()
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
            async def stop_player():
                nonlocal player
                if self.state.get('voice_envelope'):self.state['voice_envelope'].clear()
                if player:
                    if player.returncode is None:
                        with contextlib.suppress(ProcessLookupError):player.kill()
                    await player.wait()
                    if self.state.get('speech_player') is player:self.state.pop('speech_player',None)
                    player=None
            buffered=guard and isinstance(local.speech,Speech)
            if buffered and hasattr(local.speech,'cls'):
                endpoint.cue=await asyncio.to_thread(ReplyCue,local.speech)
            frames=asyncio.Queue(maxsize=300)
            newest_voice=0
            for block in lead:frames.put_nowait((0,block))
            barge=Interruption() if buffered else None
            meter=Endpoint(conversational=guard)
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
                nonlocal last_activity,waiting_since,replay
                blocked=False
                deferred=None
                while True:
                    if self.state.get('alarm_active'):return 'alarm'
                    if self.state.get('muted'):return 'muted'
                    timeout=c.get('response_timeout',45)
                    if waiting_since and not speaking and time.monotonic()-waiting_since>timeout:raise TimeoutError('Réponse Gemini absente')
                    if speaking and time.monotonic()-last_activity>timeout:raise TimeoutError('Flux vocal interrompu')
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
                            blocked=True
                        # A buffered read may complete without yielding to receive().
                        await asyncio.sleep(0)
                        continue
                    blocked=False
                    chunk=normalize_audio(chunk,c)
                    if not guard:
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
                        if priority.matches_stop(text,c.get('stop_phrase',priority.DEFAULT)):
                            if self.state.get('request_stop'):self.state['request_stop']()
                            return 'sleep'
                        if matches(text,c['sleep_phrase']):return 'sleep'
                        if guard:
                            # Do not trigger device actions from an incomplete clause.
                            continuing=deferred or (buffered and newest_voice>sequence)
                            action=None if continuing or languages.request(text) else await local.music.command(text)
                            if action=='playing':return 'music'
                            if action in ('propose','declined'):
                                question=local.music.suggest() if action=='propose' else 'D’accord, on laisse tomber.'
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
                nonlocal player,last_activity,speaking,after_turn,audio_played,queued_music,waiting_since,tool_busy,replay
                tempo=None
                searches=0
                while True:
                    msg=json.loads(await ws.recv()); s=msg.get('serverContent',{})
                    if msg.get('error'):raise RuntimeError(str(msg['error']))
                    if msg.get('goAway'):return 'reconnect'
                    if s.get('modelTurn'):
                        last_activity=time.monotonic()
                        if not speaking:self.state['face']='think'
                    # Never replay a turn after an action, audible output or cancellation.
                    if msg.get('toolCall') or s.get('interrupted') or s.get('turnComplete'):
                        replay=None
                    if msg.get('toolCall'):
                        self.state['face']='think';tool_busy=True;responses=[]
                        for call in msg['toolCall'].get('functionCalls',[]):
                            async def dispatch(name,args):
                                nonlocal after_turn,queued_music,searches
                                if name=='manu_recherche':
                                    searches+=1
                                    if searches>4:return {'ok':False,'message':'Limite atteinte, résume les éléments déjà vérifiés.'}
                                    return await internet.research(args,c)
                                if searches and name not in ('manu_expression',):
                                    return {'ok':False,'message':'Demande une nouvelle confirmation avant une action après la recherche.'}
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
                                        return {'ok':True,'pending':True,'message':'Lecture demandée, vérification après la réponse vocale. Ne dis pas qu’elle a déjà démarré.'}
                                    if args.get('action')=='stop':queued_music=None
                                    return await local.music.act(args)
                                return {'ok':False,'message':'Action inconnue.'}
                            if not hasattr(self,'calls'):self.calls=Calls()
                            response=await self.calls.run(call,dispatch)
                            responses.append({'id':call.get('id'),'name':call.get('name'),'response':response})
                        if responses:await ws.send(json.dumps({'toolResponse':{'functionResponses':responses}}))
                        tool_busy=False
                    if not guard and s.get('inputTranscription',{}).get('text'):
                        user.append(s['inputTranscription']['text']); last_activity=time.monotonic()
                        if priority.matches_stop(''.join(user),c.get('stop_phrase',priority.DEFAULT)):
                            if self.state.get('request_stop'):self.state['request_stop']()
                            return 'sleep'
                        event=control(normalize(''.join(user)))
                        if not speaking and event and event[0] not in ('step','volume','voice_step','voice_volume','language'):
                            if await local.music.adjust(''.join(user))=='adjusted':
                                self.state['pending_prompt']='Confirme brièvement le nouveau réglage.'
                                return 'reconnect'
                        if not speaking and not waiting_since and split_cue(''.join(user))[1]:
                            waiting_since=time.monotonic()
                            self.state['face']='think'
                            await ws.send(json.dumps({'realtimeInput':{'audioStreamEnd':True}}))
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
                            if len(raw)<4 or len(raw)%2:continue
                            replay=None
                            metrics.first_audio()
                            opening=not player or player.returncode is not None
                            if opening:
                                player=await asyncio.create_subprocess_exec('aplay','-q','-D',c['speaker'],'-t','raw','-f','S16_LE','-c','1','-r','24000','--buffer-time=240000','--period-time=20000',stdin=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL)
                            self.state['speech_player']=player
                            self.state['face']='talk'; speaking=True; audio_played=True; last_activity=time.monotonic()
                            if opening:
                                if not guard:
                                    target=languages.request(''.join(user))
                                    if target:self.state['spoken_language']=target
                                tempo=Tempo(c,profile,language=self.state.get('spoken_language'))
                            pcm=tempo.feed(output_audio(raw,c))
                            if opening:pcm=jack_lead(24000,c['volume'])+pcm
                            env=self.state.get('voice_envelope')
                            if barge:barge.push(pcm)
                            if env:env.push(pcm)
                            player.stdin.write(pcm); await asyncio.wait_for(player.stdin.drain(),10)
                    if s.get('turnComplete') or s.get('interrupted'):
                        searches=0
                        if s.get('turnComplete') and self.pool:self.pool.healthy(key)
                        # Some Live turns deliver transcription without PCM. Use local voice only if no audio was received.
                        fallback=''.join(bot).strip() if s.get('turnComplete') and not s.get('interrupted') and not audio_played and not after_turn else ''
                        if s.get('interrupted'):bot.clear()
                        if player and player.stdin and not player.stdin.is_closing():
                            end=tempo.feed(final=True) if tempo and not s.get('interrupted') else b''
                            if end and self.state.get('voice_envelope'):self.state['voice_envelope'].push(end)
                            tail=end+jack_silence(24000)
                            if barge:barge.push(tail)
                            player.stdin.write(tail)
                            await asyncio.wait_for(player.stdin.drain(),10)
                            player.stdin.close()
                        if player:
                            try:
                                code=await asyncio.wait_for(player.wait(),15)
                                if code:log.warning('Fin de lecture ALSA code %s',code)
                            except asyncio.TimeoutError:await stop_player()
                            if self.state.get('speech_player') is player:self.state.pop('speech_player',None)
                            player=None
                        if self.state.get('voice_envelope'):self.state['voice_envelope'].clear()
                        if fallback:
                            speaking=True;await local.say(fallback[:1200]);speaking=False
                        await persist(completed=bool(s.get('turnComplete') and not s.get('interrupted')))
                        audio_played=False
                        if queued_music is not None and s.get('turnComplete') and not s.get('interrupted'):
                            result=await local.music.act(queued_music);queued_music=None
                            if result.get('playing'):return 'music'
                            speaking=True
                            await local.say(result['message'])
                            speaking=False
                        elif s.get('interrupted'):queued_music=None
                        if after_turn:return after_turn
                        waiting_since=0.;speaking=False; self.state['face']='listen';self.state['emotion']='normal';last_activity=time.monotonic()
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
