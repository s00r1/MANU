"""Bounded, per-person long-term memory retrieval using local SQLite only."""
import heapq, re, unicodedata, time, sqlite3

def tokens(text, limit=None):
    s=unicodedata.normalize('NFKD',str(text).casefold())
    s=''.join(c for c in s if not unicodedata.combining(c))
    stop={'dans','avec','pour','cette','quel','quelle','quels','quelles','quoi','quand','comment','est','sont','les','des','une','manu','souviens','rappelle','moi','toi','parle','avoir','avais','nous','vous','mon','mes','son','ses','que','qui','sur','plus','fois','dit','dire'}
    return list(dict.fromkeys(w for w in re.findall(r'[a-z0-9]{3,}',s) if w not in stop))[:limit]

class Memory:
    def __init__(self,store):
        self.store=store
        with store.connect() as c:
            c.execute('CREATE TABLE IF NOT EXISTS facts(id INTEGER PRIMARY KEY, profile TEXT NOT NULL, content TEXT NOT NULL, updated REAL NOT NULL, UNIQUE(profile,content))')
            c.execute('CREATE INDEX IF NOT EXISTS facts_profile ON facts(profile,updated)')
            try:
                c.execute("CREATE VIRTUAL TABLE IF NOT EXISTS messages_fts USING fts5(content, content='messages', content_rowid='id', tokenize='unicode61 remove_diacritics 2')")
                present=c.execute("SELECT 1 FROM sqlite_master WHERE type='trigger' AND name='messages_fts_insert'").fetchone()
                c.execute("CREATE TRIGGER IF NOT EXISTS messages_fts_insert AFTER INSERT ON messages BEGIN INSERT INTO messages_fts(rowid,content) VALUES(new.id,new.content); END")
                c.execute("CREATE TRIGGER IF NOT EXISTS messages_fts_delete AFTER DELETE ON messages BEGIN INSERT INTO messages_fts(messages_fts,rowid,content) VALUES('delete',old.id,old.content); END")
                if not present:c.execute("INSERT INTO messages_fts(messages_fts) VALUES('rebuild')")
                self.fts=True
            except sqlite3.OperationalError:self.fts=False
    def permitted(self,profile):
        return profile!='invité' or self.store.config.get('guest_memory',False)
    def put(self,profile,text):
        text=str(text).strip()
        if not self.permitted(profile):return False
        if not text or len(text)>500:raise ValueError('Souvenir : 1 à 500 caractères.')
        with self.store.connect() as c:
            c.execute('INSERT INTO facts(profile,content,updated) VALUES(?,?,?) ON CONFLICT(profile,content) DO UPDATE SET updated=excluded.updated',(profile,text,time.time()))
            c.execute('DELETE FROM facts WHERE profile=? AND id NOT IN (SELECT id FROM facts WHERE profile=? ORDER BY updated DESC LIMIT 1000)',(profile,profile))
        return True
    def list(self,profile):
        if not self.permitted(profile):return []
        with self.store.connect() as c:return c.execute('SELECT id,content FROM facts WHERE profile=? ORDER BY updated DESC LIMIT 1000',(profile,)).fetchall()
    def search(self,profile,query,limit=8):
        if not self.permitted(profile):return []
        terms=tokens(query,12)
        if not terms:return []
        wanted=set(terms)
        count=max(1,min(12,int(limit)))
        with self.store.connect() as c:
            if self.fts:
                query=' OR '.join('"'+w+'"' for w in terms)
                rows=c.execute('SELECT m.id,m.role,m.content FROM messages_fts JOIN messages m ON m.id=messages_fts.rowid WHERE messages_fts MATCH ? AND m.profile=? ORDER BY bm25(messages_fts),m.id DESC LIMIT 200',(query,profile))
            else:
                rows=c.execute('SELECT id,role,content FROM messages WHERE profile=? ORDER BY id DESC LIMIT 20000',(profile,))
            # Keep only the best matches, even on SQLite builds without FTS5.
            def matches():
                for i,role,content in rows:
                    score=len(wanted.intersection(tokens(content)))
                    if score:
                        yield score,0,i,role,content[:600]
            ranked=heapq.nlargest(count,matches())
        for i,content in self.list(profile):
            score=len(set(terms)&set(tokens(content)))
            if score:ranked.append((score,1,i,'souvenir',content))
        ranked.sort(reverse=True)
        return [{'type':r[3],'texte':r[4]} for r in ranked[:count]]
    def forget(self,profile,fact_id):
        if not self.permitted(profile):return False
        with self.store.connect() as c:
            row=c.execute('SELECT content FROM facts WHERE id=? AND profile=?',(int(fact_id),profile)).fetchone()
            if not row:return False
            c.execute('DELETE FROM facts WHERE id=? AND profile=?',(int(fact_id),profile))
        # Also remove exact matching legacy preference lines, not unrelated transcripts.
        with self.store.lock:
            p=self.store.config['profiles'].get(profile,{})
            p['preferences']='\n'.join(line for line in p.get('preferences','').splitlines() if line!=row[0]);self.store.save()
        return True
    def act(self,profile,args):
        if not self.permitted(profile):return {'ok':False,'message':'Mémoire désactivée pour ce profil.'}
        try:
            action=args.get('action')
            if action=='search':return {'ok':True,'souvenirs':self.search(profile,args.get('text',''))}
            if action=='remember':return {'ok':self.put(profile,args.get('text','')),'message':'Souvenir enregistré.'}
            if action=='list':return {'ok':True,'souvenirs':[{'id':i,'texte':t} for i,t in self.list(profile)[:30]]}
            if action=='forget':
                ok=self.forget(profile,args.get('id'));return {'ok':ok,'message':'Souvenir supprimé. Les transcriptions historiques ne sont pas effacées.' if ok else 'Souvenir introuvable.'}
            raise ValueError('Action mémoire inconnue.')
        except (ValueError,TypeError) as e:return {'ok':False,'message':str(e)}

MEMORY_TOOL={'name':'manu_memory','description':'Mémoire locale du seul interlocuteur actuel. Recherche les échanges anciens avant de répondre sur le passé. Enregistre uniquement un fait durable demandé ou une préférence claire. Ne supprime un souvenir que sur demande explicite et après identification de son numéro. Ne prétends pas effacer l’historique via cet outil.','parameters':{'type':'OBJECT','properties':{'action':{'type':'STRING','enum':['search','remember','list','forget']},'text':{'type':'STRING'},'id':{'type':'INTEGER'}},'required':['action']}}
