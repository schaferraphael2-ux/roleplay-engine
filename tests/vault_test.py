# The big storage (IndexedDB): moving over, closing the page, several tabs, an older version in between, and a browser that refuses.
#   python3 vault_test.py [beta]
import os,sys,json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import ready
BETA='beta' in sys.argv;SRC='../beta/index.html' if BETA else '../index.html';URL='https://me.github.io/e/'+('beta/' if BETA else '');P='rpebeta.' if BETA else 'rpe.'
CHROME=next((x for x in ('/usr/bin/google-chrome','/usr/bin/chromium') if os.path.exists(x)),None)
STORY=json.load(open('story.json'));bad=n=0;er=[]
def ok(k,v,x=''):
    global bad,n;n+=1
    if v is not True:bad+=1;print('FAIL',k,v,x)
def old(ids):      # what the older version has left in localStorage
    d={P+'settings':'{"maxWords":77}',P+'templates':'[]',P+'index':json.dumps([{'id':i,'title':'T'+i,'updatedAt':a} for i,a in ids])}
    for i,a in ids:d[P+'story.'+i]=json.dumps({**STORY,'id':i,'title':'T'+i,'updatedAt':a})
    return d
SAVED="(k)=>vaultAll(vault.db).then(m=>m.get(k)?.v??null)"
DONE="async()=>{flush();while(vault.busy||vault.todo.size)await new Promise(r=>setTimeout(r,5))}"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME)
    def ctx(ls=None,init=None):
        c=b.new_context()
        if init:c.add_init_script(init)
        c.route('https://me.github.io/**',lambda r:r.fulfill(body=open(SRC).read() if r.request.url==URL else '<p>',content_type='text/html'))
        c.route('https://openrouter.ai/**',lambda r:r.abort());c.route('https://api.github.com/**',lambda r:r.abort())
        if ls:x=c.new_page();x.goto('https://me.github.io/seed');x.evaluate("d=>{for(const k in d)localStorage[k]=d[k]}",ls);x.close()
        return c
    def tab(c,wait=True):
        g=c.new_page();g.on('pageerror',lambda e:er.append(str(e)));g.goto(URL);return g
    # moving over
    o=old([('A',100),('B',50)]);c=ctx(o);g=tab(c)
    ok('moved',g.evaluate("()=>vault.on&&index.map(x=>x.id).join()=='A,B'&&story.title=='TA'&&settings.maxWords==77"))
    ok('backup untouched',g.evaluate("o=>Object.keys(o).every(k=>localStorage[k]===o[k])",o));ok('same text',g.evaluate(SAVED,P+'story.B')==o[P+'story.B'])
    g.evaluate("()=>{story.title='NEW';save();removeStory('B')}");g.evaluate(DONE);g.reload()
    ok('second start reads the vault',g.evaluate("()=>story.title=='NEW'&&index.length==1"));ok('deleted stays deleted',g.evaluate("()=>!loadStory('B')&&!!localStorage[PRE+'story.B']"))
    # a backup file before anything moves
    o=old([('A',100),('B',50)]);o[P+'apikey']='sk-secret-123456789';o[P+'story.B']=o[P+'story.B'].replace('"TB"','"TB sk-secret-123456789"');c2=ctx(o);g2=c2.new_page();dl=[];g2.on('download',lambda d:dl.append(d));g2.goto(URL);g2.wait_for_timeout(300)
    tx=open(dl[0].path(),encoding='utf-8').read() if dl else '';ok('backup file, once',len(dl)==1 and dl[0].suggested_filename.startswith('roleplay backup'));ok('no key in it','sk-secret' not in tx)
    ok('can be loaded again',g2.evaluate("t=>{const r=readSave(t);return r.stories.length==2&&r.stories.some(x=>x.title=='TA'&&x.messages.length==loadStory('A').messages.length)}",tx));ok('user is told',g2.evaluate("()=>$('#toast').textContent.includes('downloads')"))
    g2.reload();g2.wait_for_timeout(200);ok('not again',len(dl)==1);c3=ctx();g3=c3.new_page();d3=[];g3.on('download',lambda d:d3.append(d));g3.goto(URL);g3.wait_for_timeout(200);ok('nothing for a new user',d3==[]);c2.close();c3.close()
    # closing at once
    g.evaluate("()=>{story.title='LAST SECOND';save()}");g.close();g=tab(c);ok('closed before the timer',g.evaluate("()=>story.title")=='LAST SECOND')
    g.evaluate("()=>{vault.db.transaction=()=>({objectStore:()=>({put(){},delete(){}})});addStory(blankStory('KILLED'));story.title='LATE';save();}");g.evaluate("()=>{flush();keepLate()}");g.close()
    g=tab(c);ok('never confirmed, still there',g.evaluate("()=>index.some(x=>x.title=='KILLED')&&loadStory('A').title=='LATE'"));ok('late entries cleared',g.evaluate("()=>!Object.keys(localStorage).some(k=>k.startsWith(LATE))"))
    g.evaluate("()=>{localStorage[LATE+K.story('A')]='5|{\"title\":\"ANCIENT\",\"messages\":[]}'}");g.close();g=tab(c);ok('an older late entry loses',g.evaluate("()=>loadStory('A').title")=='LATE')
    g.evaluate("()=>{vault.db.transaction=()=>({objectStore:()=>({put(){},delete(){}})});const x=index.find(x=>x.title=='KILLED');removeStory(x.id)}");g.close();g=tab(c);ok('deleted in the last second',g.evaluate("()=>!index.some(x=>x.title=='KILLED')"))
    # big
    g.evaluate("()=>{for(let i=0;i<6;i++){const s=blankStory('BIG'+i);s.messages=[{id:uid(),role:'story',text:'x'.repeat(5e6),witnesses:[]}];addStory(s)}}");g.evaluate(DONE);g.reload()
    ok('30 million characters',g.evaluate("()=>index.filter(x=>x.title.startsWith('BIG')).length==6&&index.filter(x=>x.title.startsWith('BIG')).every(x=>loadStory(x.id).messages[0].text.length==5e6)&&makeRoom(1e8)"));g.evaluate("()=>{for(const x of [...index])if(x.title.startsWith('BIG'))removeStory(x.id)}");g.evaluate(DONE)
    # two tabs
    h=tab(c);g.evaluate("()=>{addStory(blankStory('FROM G'));const s=loadStory('A');s.title='G SAYS';save(s);flush()}");h.wait_for_timeout(200)
    ok('other tab hears it',h.evaluate("()=>index.some(x=>x.title=='FROM G')&&loadStory('A').title=='G SAYS'"));h.evaluate("()=>{removeStory(index.find(x=>x.title=='FROM G').id)}");g.wait_for_timeout(200);ok('and deleting too',g.evaluate("()=>!index.some(x=>x.title=='FROM G')"))
    h.evaluate("()=>{vault.channel.onmessage=null}");g.evaluate("()=>{const s=loadStory('A');s.title='WHILE ASLEEP';save(s);addStory(blankStory('N2'))}");g.evaluate(DONE);h.evaluate("()=>vaultLook()")
    ok('a tab that slept looks again',h.evaluate("()=>loadStory('A').title=='WHILE ASLEEP'&&index.some(x=>x.title=='N2')"))
    g.evaluate("()=>removeStory(index.find(x=>x.title=='N2').id)");g.evaluate(DONE);h.evaluate("()=>vaultLook()");ok('and misses what is gone',h.evaluate("()=>!index.some(x=>x.title=='N2')"));h.close()
    # both tabs add at the same moment, the list of one overwrites the other: the stories count
    g.evaluate("()=>{store.set(K.index,'[]')}");g.evaluate("async()=>{while(vault.busy||vault.todo.size)await new Promise(r=>setTimeout(r,5))}");g.reload();ok('lost list is rebuilt',g.evaluate("()=>index.some(x=>x.id=='A')"))
    # the connection is closed by the browser
    g.evaluate("()=>{vault.db.close();story=loadStory('A');story.title='REOPENED';save()}");g.evaluate(DONE);ok('connection comes back',json.loads(g.evaluate(SAVED,P+'story.A'))['title']=='REOPENED')
    # no room, then room again
    g.evaluate("()=>{window.T=vault.db.transaction.bind(vault.db);vault.db.transaction=()=>{throw new DOMException('x','QuotaExceededError')};story.title='NO ROOM';save();flush()}");g.wait_for_timeout(100)
    ok('says so once',g.evaluate("()=>$('#errors').textContent.split('no room left').length")==2);g.evaluate("()=>{vault.db.transaction=T}");g.wait_for_timeout(5400);ok('tries again',json.loads(g.evaluate(SAVED,P+'story.A'))['title']=='NO ROOM' and g.evaluate("()=>!vault.full"))
    # small things push the backup out, not the other way round
    ok('small things find room',g.evaluate("""()=>{let k=0;const B=!!BETA;localStorage[K.story('OLDBIG')]='o'.repeat(1e6);const used=()=>Object.keys(localStorage).reduce((a,k)=>a+k.length+localStorage[k].length,0);const top=B?4.2e6:5.24e6;localStorage.fill='f'.repeat(top-used()-60);settings.worn='w';const r=store.set(K.settings,JSON.stringify(settings)+' '.repeat(5000));localStorage.removeItem('fill');return r&&!localStorage[K.story('OLDBIG')]}"""));g.close()
    # an older version was used in between
    c=ctx(old([('A',100),('B',50),('C',10)]));g=tab(c);g.evaluate("()=>{const s=loadStory('B');s.title='B NEW';s.updatedAt=900;writeStory(s);}");g.evaluate(DONE);g.close()
    x=c.new_page();x.goto('https://me.github.io/seed');m=old([('D',300),('A',200),('B',210),('C',10)]);m[P+'story.A']=m[P+'story.A'].replace('"TA"','"A OLDER VERSION"');x.evaluate("d=>{for(const k in d)localStorage[k]=d[k]}",m);x.close()
    g=tab(c);t=g.evaluate("()=>index.map(x=>loadStory(x.id).title).sort().join()");ok('both sides survive',t=='A OLDER VERSION,B NEW,TB (from the older version),TC,TD',t);g.reload();ok('only once',g.evaluate("()=>index.length")==5)
    # the big storage is gone
    g.evaluate("()=>{vault.db.close();return new Promise(r=>{indexedDB.deleteDatabase(vaultName(PRE)).onsuccess=r})}");g.reload();ok('backup steps in and says so',g.evaluate("()=>index.length==4&&$('#errors').textContent.includes('This is the backup')"));g.close()
    # refused from the beginning, and refused after moving
    c=ctx(old([('A',100)]),"Object.defineProperty(window,'indexedDB',{value:undefined})");g=tab(c);ok('refused: as before',g.evaluate("()=>{story.title='LS';save();flush();return !vault.on&&JSON.parse(localStorage[K.story('A')]).title=='LS'&&!localStorage[MOVED]}"))
    c=ctx(old([('A',100)]));g=tab(c);g.evaluate("()=>{story.title='V2';save()}");g.evaluate(DONE);g.close();g=c.new_page();g.add_init_script("if(!sessionStorage.fine)Object.defineProperty(window,'indexedDB',{value:undefined})")
    ready.raw_goto(g,URL);g.wait_for_selector('#opening button');ok('does not start quietly',g.evaluate("()=>!ready&&!story&&$('main').inert"));g.screenshot(path='/tmp/rpe-vault.png')
    g.click('#opening button:has-text("old copy")');g.wait_for_function(ready.READY);ok('old copy on request',g.evaluate("()=>story.title")=='TA');g.evaluate("()=>{story.messages.push({id:uid(),role:'user',text:'zz',witnesses:[]});save();flush();sessionStorage.fine=1}");g.reload()
    t=g.evaluate("()=>index.map(x=>loadStory(x.id).title).sort().join()");ok('then both are kept',t=='TA (from the older version),V2',t)
    ok('no page errors',er==[],er)
print(n,'vault checks',bad,'failed');sys.exit(1 if bad else 0)
