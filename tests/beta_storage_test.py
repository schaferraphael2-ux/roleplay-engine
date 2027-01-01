# The normal version and the test version in one browser: the test version must never write to the entries of the normal one.
import os,sys,json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import ready
CHROME=next((x for x in ('/usr/bin/google-chrome','/usr/bin/chromium') if os.path.exists(x)),None)
MOCK=open('mock.js').read();STORY=open('story.json').read();bad=n=0
def ok(k,v,x=''):
    global bad,n;n+=1
    if v is not True:bad+=1;print('FAIL',k,v,x)
LIVE="()=>JSON.stringify(Object.keys(localStorage).filter(k=>k.startsWith('rpe.')).sort().map(k=>[k,localStorage[k]]))"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME);c=b.new_context(viewport={'width':1280,'height':800})
    page=lambda f:(lambda r:r.fulfill(body=open(f).read(),content_type='text/html'))
    c.route('https://me.github.io/e/',page('../index.html'));c.route('https://me.github.io/e/beta/',page('../beta/index.html'))
    hits=[];c.route('https://api.github.com/**',lambda r:(hits.append(r.request.url),r.fulfill(status=500,body='')))
    a=c.new_page();a.goto('https://me.github.io/e/');a.evaluate(MOCK)
    a.evaluate("async t=>{const s=normStory(JSON.parse(t));s.id='LIVE1';addStory(s);openStory('LIVE1');await say('live');await idle();settings.maxWords=77;saveSettings();templates=[{id:'t1',name:'Scn',folder:'',at:1,setup:toTemplate(s)}];saveTemplates();store.set(K.cloud,JSON.stringify({repo:'me/roleplay-stories',token:'tok-123456789'}));flush()}",STORY)
    a.close();a=c.new_page();a.goto('about:blank')
    g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));g.goto('https://me.github.io/e/beta/');before=g.evaluate(LIVE);g.evaluate(MOCK.replace("store.set(K.key,'sk-test-123456789');",''))
    ok('marked',g.evaluate("()=>BETA&&!$('#betaTag').hidden&&document.title.startsWith('Test')"));ok('settings and key taken over',g.evaluate("()=>settings.maxWords==77&&store.get(K.key)=='sk-test-123456789'&&localStorage['rpebeta.apikey']=='sk-test-123456789'"))
    ok('offers copies',g.evaluate("()=>$('#dlg').open&&$('#dlg').textContent.includes('Hogwarts')&&$('#dlg').textContent.includes('Scenarios (1)')"));g.screenshot(path='/tmp/rpe-b0.png');g.click('#dlg button:has-text("Copy")')
    ok('copied',g.evaluate("()=>story.title.startsWith('Hogwarts')&&story.id!='LIVE1'&&story.messages.length==3&&templates.length==1&&!index.some(x=>x.title=='The lighthouse inn')"),g.evaluate("()=>[story.title,story.messages.length,index]"))
    g.evaluate("async()=>{await say('beta');await idle();await travel({text:'x',scenario:templates[0],along:[],keepPowers:true,narrated:true,wish:'',branch:true});branchAt(story.messages[1]);settings.maxWords=99;saveSettings();removeStory(index.at(-1).id);templates=[];saveTemplates();store.del(K.key);flush();cloudSoon(1);await cloudSync();await W(300)}")
    ok('normal version untouched',g.evaluate(LIVE)==before);ok('no sync',g.evaluate("()=>!cloudOn()&&$('#cloudBtn').hidden") and not hits,hits)
    ok('space is kept free',g.evaluate("()=>{const r=store.set('rpebeta.x','x'.repeat(4.1e6)),s=store.set('rpebeta.y','y'.repeat(3e5));let l=true;try{localStorage.setItem('rpe.probe','z'.repeat(5e5));localStorage.removeItem('rpe.probe')}catch{l=false}store.del('rpebeta.x');return r===true&&s===false&&l}"))
    lc=b.new_context();lc.add_init_script("Object.defineProperty(window,'indexedDB',{value:undefined})");lc.route('https://me.github.io/e/beta/',page('../beta/index.html'));lg=lc.new_page();lg.goto('https://me.github.io/e/beta/');lg.evaluate("t=>{localStorage['rpe.index']='[]';const s=normStory(JSON.parse(t));s.id=uid();addStory(s);openStory(s.id)}",STORY)
    ok('works without IndexedDB',lg.evaluate("()=>!vault.on&&!!localStorage['rpebeta.story.'+story.id]"))
    r=lg.evaluate("""async()=>{const out={},s=story,LV=()=>JSON.stringify(Object.keys(localStorage).filter(k=>k.startsWith('rpe.')).sort().map(k=>[k,localStorage[k]])),l0=LV();const used=()=>Object.keys(localStorage).reduce((a,k)=>a+k.length+localStorage[k].length,0);
      for(const m of s.messages)m.trace={status:'ok',draft:'D'.repeat(50),problems:[],auto:[],notes:{}};for(let i=0;i<30;i++)s.messages.push({id:uid(),role:'story',text:'t'+i,witnesses:[],cost:{total:1,steps:{},calls:[{step:'narrator',cost:1}]},trace:{status:'ok',draft:'D'.repeat(20000),problems:[],auto:[],notes:{}}});
      save(s);flush();const size=localStorage['rpebeta.story.'+s.id].length,need=freshSize(s,2);out.small=need<size/2;
      store.set('rpebeta.fill','x'.repeat(4.2e6-used()-size+20000));out.old=roomFor('rpebeta.story.x',JSON.stringify(s));out.first=makeRoom(need)&&!!s.messages[0].trace;
      store.set('rpebeta.fill','x'.repeat(localStorage['rpebeta.fill'].length+4.2e6-used()-need+60000));out.tight=roomFor('rpebeta.story.x','x'.repeat(need));out.slimmed=makeRoom(need)&&!s.messages[0].trace&&!s.messages[5].cost.calls&&!!s.messages.at(-1).trace&&s.messages.at(-3).text=='t27';
      store.set('rpebeta.fill','x'.repeat(localStorage['rpebeta.fill'].length+4.2e6-used()-5000));out.full=makeRoom(need);out.says=noRoom().includes('test version is full')&&noRoom().includes('The normal version uses');out.live=LV()==l0;store.del('rpebeta.fill');return out}""")
    ok('room for a fresh story',r=={'small':True,'old':False,'first':True,'tight':False,'slimmed':True,'full':False,'says':True,'live':True},r)
    g.evaluate("()=>{showStories()}");g.screenshot(path='/tmp/rpe-b1.png');ok('menu',g.evaluate("()=>$('#dlg').textContent.includes('Sync is off in the test version')"));g.reload();ok('second start is quiet',g.evaluate("()=>!$('#dlg').open&&settings.maxWords==99"));ok('no errors',er==[],er)
    f=b.new_context();f.route('https://me.github.io/e/beta/',page('../beta/index.html'));x=f.new_page();x.goto('https://me.github.io/e/beta/');ok('without a normal version',x.evaluate("()=>!$('#dlg').open&&story.title=='The lighthouse inn'"))
    # a normal version that has already moved into the big storage
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME);c=b.new_context();new=open('../beta/index.html').read()
    c.route('https://me.github.io/e/**',lambda r:r.fulfill(body=new,content_type='text/html'));a=c.new_page();a.goto('https://me.github.io/e/')
    a.evaluate("async t=>{const s=normStory(JSON.parse(t));s.id='LIVE2';s.title='IN THE VAULT';addStory(s);while(vault.busy||vault.todo.size)await new Promise(r=>setTimeout(r,5))}",STORY);A="()=>vaultAll(vault.db).then(m=>JSON.stringify([...m]))";before=a.evaluate(A)
    g=c.new_page();g.goto('https://me.github.io/e/beta/');g.click('#dlg button:has-text("Copy")');ok('copies out of the vault',g.evaluate("()=>BETA&&story.title=='IN THE VAULT'&&story.id!='LIVE2'"));g.evaluate("()=>{story.title='CHANGED';save();flush()}");g.wait_for_timeout(200);ok('normal vault untouched',a.evaluate(A)==before and not a.evaluate("()=>localStorage['rpe.story.LIVE2']"))
print(n,'storage checks',bad,'failed');sys.exit(1 if bad else 0)
