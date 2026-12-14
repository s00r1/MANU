import asyncio, json, base64, time, contextlib, urllib.parse, logging
from .core import KeyPool
from .local import Local, open_mic, terminate, matches, normalize
from .audio import normalize_audio, output_audio
from .alarms import ALARM_TOOL
from .face import FACE_TOOL, expression
log=logging.getLogger('manu')
class Live:
    def __init__(self,store,state):self.store=store; self.state=state; self.pool=None
    async def run(self):
        self.pool=self.state.get('key_pool') or KeyPool(self.store.config['keys']);self.state['key_pool']=self.pool; c=self.store.config; local=Local(self.store,self.state)
        try:
            while True:
                try:
                    profile=await local.wait()
                except asyncio.CancelledError:raise
                except Exception:
                    self.state['face']='error';self.state['message']='Micro ou modèles locaux indisponibles';log.warning('Micro ou Vosk indisponible');await asyncio.sleep(10);continue
                self.state['profile']=profile
                while True:
                    key=self.pool.choose()
                    if not key:
                        self.state['face']='error';self.state['message']='Clés indisponibles';local.local_until=time.monotonic()+60;await local.say('Je suis hors connexion. Les réveils et minuteurs restent disponibles.');break
                    try:
                        result=await self.session(key,profile,local)
                        if result in ('sleep','music','muted','alarm'):break
                        await asyncio.sleep(.5)
                    except asyncio.CancelledError:raise
                    except Exception as e:
                        code=getattr(e,'code',None) or getattr(e,'status_code',None) or getattr(getattr(e,'response',None),'status_code',None)
                        reason=(getattr(e,'reason','') or str(e)).lower()
                        if code in (429,1013) or 'resource_exhausted' in reason or 'quota' in reason or 'rate limit' in reason:self.pool.cool(key,300)
                        elif code in (401,403) or 'api key not valid' in reason:self.pool.disable(key)
                        else:
                            self.state['face']='error';self.state['message']='Connexion à rétablir';log.warning('Échec session (%s)',type(e).__name__);local.local_until=time.monotonic()+60;await local.say('Connexion indisponible. Je peux toujours gérer les réveils localement.');break
                        self.state['face']='think';self.state['message']='Reconnexion';await asyncio.sleep(1)
        finally:await local.music.stop()
    async def session(self,key,profile,local):
        import websockets
        c=self.store.config; self.state['face']='think'
        url='wss://generativelanguage.googleapis.com/ws/google.ai.generativelanguage.v1beta.GenerativeService.BidiGenerateContent?'+urllib.parse.urlencode({'key':key})
        setup={'model':'models/'+c['model'].removeprefix('models/'), 'generationConfig':{'responseModalities':['AUDIO'],'speechConfig':{'voiceConfig':{'prebuiltVoiceConfig':{'voiceName':c['profiles'].get(profile,{}).get('voice') or c['voice']}}}},'systemInstruction':{'parts':[{'text':self.store.prompt(profile)}]},'inputAudioTranscription':{},'outputAudioTranscription':{}}
        setup['tools']=[{'functionDeclarations':[ALARM_TOOL,FACE_TOOL]}]
        if c['search']:setup['tools'].append({'googleSearch':{}})
        async with websockets.connect(url,open_timeout=15,max_size=4*1024*1024) as ws:
            await ws.send(json.dumps({'setup':setup})); ack=json.loads(await asyncio.wait_for(ws.recv(),20))
            if 'setupComplete' not in ack:raise RuntimeError('Setup rejected '+str(ack.get('error',{})))
            self.state['face']='muted' if self.state.get('muted') else 'listen'; self.state['message']='En ligne'
            pending=self.state.pop('pending_prompt',None)
            if pending:await ws.send(json.dumps({'clientContent':{'turns':[{'role':'user','parts':[{'text':pending}]}],'turnComplete':True}}))
            mic=await open_mic(c); recognizer=local.speech.recognizer()
            player=None; user=[]; bot=[]; last_activity=time.monotonic(); speaking=False
            def persist():
                u=''.join(user); self.store.add(profile,'utilisateur',u); self.store.remember(profile,u);self.store.add(profile,'Manu',''.join(bot));user.clear();bot.clear()
            async def stop_player():
                nonlocal player
                if self.state.get('voice_envelope'):self.state['voice_envelope'].clear()
                if player:
                    if player.returncode is None:
                        with contextlib.suppress(ProcessLookupError):player.kill()
                    await player.wait(); player=None
            async def record():
                nonlocal last_activity
                while True:
                    if self.state.get('alarm_active'):return 'alarm'
                    if self.state.get('muted'):return 'muted'
                    if not speaking and time.monotonic()-last_activity>c['idle_seconds']:return 'sleep'
                    chunk=await mic.stdout.readexactly(3200)
                    if self.state.get('alarm_active'):return 'alarm'
                    if self.state.get('muted'):return 'muted'
                    if speaking and not c.get('full_duplex'):
                        recognizer.Reset();continue
                    chunk=normalize_audio(chunk,c)
                    result=await asyncio.to_thread(local.speech.feed,recognizer,chunk)
                    if result:
                        text=result.get('text','')
                        if text:last_activity=time.monotonic()
                        if matches(text,c['sleep_phrase']) or matches(text,'manu dors'):return 'sleep'
                        music=None if local.alarms.is_complex(text) else await local.music.command(text)
                        if music:
                            self.state['message']='Musique indisponible' if music=='missing' else music
                            if music=='playing':return 'music'
                    await ws.send(json.dumps({'realtimeInput':{'audio':{'data':base64.b64encode(chunk).decode(),'mimeType':'audio/pcm;rate=16000'}}}))
            async def receive():
                nonlocal player,last_activity,speaking
                while True:
                    msg=json.loads(await ws.recv()); s=msg.get('serverContent',{})
                    if msg.get('error'):raise RuntimeError(str(msg['error']))
                    if msg.get('goAway'):return 'reconnect'
                    if msg.get('toolCall'):
                        responses=[]
                        for call in msg['toolCall'].get('functionCalls',[]):
                            name=call.get('name');args=call.get('args') or {}
                            if name=='manu_alarm':response=local.alarms.act(profile,args)
                            elif name=='manu_expression':response=expression(self.state,args.get('expression'))
                            else:response={'ok':False,'message':'Action inconnue.'}
                            responses.append({'id':call.get('id'),'name':name,'response':response})
                        if responses:await ws.send(json.dumps({'toolResponse':{'functionResponses':responses}}))
                    if s.get('inputTranscription',{}).get('text'):
                        user.append(s['inputTranscription']['text']); last_activity=time.monotonic()
                    if s.get('outputTranscription',{}).get('text'):
                        text=s['outputTranscription']['text'];bot.append(text); last_activity=time.monotonic()
                        t=normalize(''.join(bot))
                        self.state['emotion']='happy' if any(w in t.split() for w in ('super','bravo','genial','excellent')) else 'soft' if any(w in t for w in ('desole','courage','triste')) else 'surprise' if any(w in t.split() for w in ('incroyable','waouh')) else 'normal'
                    if s.get('interrupted'):
                        await stop_player(); speaking=False; self.state['face']='listen'
                    for part in s.get('modelTurn',{}).get('parts',[]):
                        data=part.get('inlineData',{})
                        if data.get('data') and data.get('mimeType','').startswith('audio/'):
                            if not player or player.returncode is not None:
                                player=await asyncio.create_subprocess_exec('aplay','-q','-D',c['speaker'],'-t','raw','-f','S16_LE','-c','1','-r','24000','--buffer-time=100000','--period-time=20000',stdin=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL)
                            self.state['face']='talk'; speaking=True; last_activity=time.monotonic()
                            pcm=output_audio(base64.b64decode(data['data']),c)
                            env=self.state.get('voice_envelope')
                            if env:env.push(pcm)
                            player.stdin.write(pcm); await player.stdin.drain()
                    if s.get('turnComplete') or s.get('interrupted'):
                        persist()
                        if player and player.stdin and not player.stdin.is_closing():player.stdin.close()
                        if player: await player.wait(); player=None
                        if self.state.get('voice_envelope'):self.state['voice_envelope'].clear()
                        speaking=False; self.state['face']='listen';self.state['emotion']='normal';last_activity=time.monotonic()
            tasks=[asyncio.create_task(record()),asyncio.create_task(receive())]
            try:
                done,pending=await asyncio.wait(tasks,return_when=asyncio.FIRST_COMPLETED)
                for t in done:
                    result=t.result()
                    if result:return result
            finally:
                for t in tasks:t.cancel()
                await asyncio.gather(*tasks,return_exceptions=True)
                persist()
                await stop_player()
                if mic.returncode is None:
                    with contextlib.suppress(ProcessLookupError):mic.kill()
                await mic.wait()
