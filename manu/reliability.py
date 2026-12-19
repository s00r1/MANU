"""Cloud failure classification and bounded idempotent tool responses."""
import json,time,hashlib,copy,re

def retry_delay(exc):
    response=getattr(exc,'response',None)
    headers=getattr(response,'headers',{}) or {}
    try:
        v=float(headers.get('Retry-After',''))
        if 0<v<=86400:return v
    except (TypeError,ValueError):pass
    m=re.search(r"(?:retryDelay|retry_delay)['\"]?\s*:\s*['\"]?(\d+(?:\.\d+)?)s",str(exc),re.I)
    return min(86400,float(m[1])) if m else None

def classify(exc):
    code=getattr(exc,'code',None) or getattr(exc,'status_code',None) or getattr(getattr(exc,'response',None),'status_code',None)
    reason=(str(getattr(exc,'reason','') or '')+' '+str(exc)).lower()
    if code in (429,1013) or any(t in reason for t in ('resource_exhausted','quota','rate limit','too many requests',"'code': 429",'"code": 429')):return 'quota'
    if code in (401,403) or any(t in reason for t in ('api key not valid','api key expired','api_key_invalid','api_key_expired','api key was reported as leaked','permission_denied','unauthenticated')):return 'auth'
    if code in (1007,1008) or 'invalid_argument' in reason or 'not_found' in reason:return 'config'
    return 'network'

class Calls:
    def __init__(self,clock=time.monotonic):self.clock=clock;self.entries={};self.recent={}
    async def run(self,call,dispatch):
        name=call.get('name','');args=call.get('args') or {};cid=call.get('id')
        if not isinstance(args,dict):return {'ok':False,'message':'Paramètres invalides.'}
        signature=hashlib.sha256(json.dumps([name,args],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        now=self.clock()
        # Do not repeat a side effect after replaying a tool call on reconnect.
        if cid and cid in self.entries:
            old,result=self.entries[cid]
            return copy.deepcopy(result) if old==signature else {'ok':False,'message':'Identifiant de commande réutilisé avec des paramètres différents.'}
        # A fresh call id can also be generated after reconnect; suppress duplicate alarm creation for 15 s.
        creating=name=='manu_alarm' and args.get('action') in ('set_absolute','set_relative')
        if creating and signature in self.recent and now-self.recent[signature][0]<15:
            result=copy.deepcopy(self.recent[signature][1])
        else:
            result=await dispatch(name,args)
            if creating and result.get('ok'):self.recent[signature]=(now,copy.deepcopy(result))
        if cid:self.entries[cid]=(signature,copy.deepcopy(result))
        while len(self.entries)>256:self.entries.pop(next(iter(self.entries)))
        self.recent={k:v for k,v in self.recent.items() if now-v[0]<15}
        return result
