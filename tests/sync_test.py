import os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
CHROME=next((x for x in ('/usr/bin/google-chrome','/usr/bin/chromium') if os.path.exists(x)),None)
import json,base64,hashlib,re
from playwright.sync_api import sync_playwright
MOCK=open('mock.js').read().replace("window.fetch=async(u,o)=>{","const rf=window.fetch.bind(window);window.fetch=async(u,o)=>{ if(String(u).includes('api.github.com')) return rf(u,o);")
files={};log=[];mode={'v':'ok','private':True,'list':None}
sha=lambda b:hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()
html=open('../beta/index.html' if 'beta' in sys.argv[1:] else '../index.html').read()
def h(route):
    r=route.request;m=r.method;p=re.sub(r'^https://api.github.com/repos/me/roleplay-stories','',r.url)
    H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'}
    J=lambda s,b:route.fulfill(status=s,headers=H,body=json.dumps(b) if not isinstance(b,str) else b)
    if m=='OPTIONS':return J(204,'')
    log.append((m,p))
    if mode['v']=='401':return J(401,{})
    if mode['v']=='404':return J(404,{})
    if p=='':return J(200,{'private':mode['private']})
    p=p.replace('/contents/','')
    if m=='GET':
        if p in files:return J(200,files[p].decode())
        d=(p+'/') if p else ''
        l=[{'name':k[len(d):],'sha':sha(v)} for k,v in (mode['list'] if mode['list'] is not None else files).items() if k.startswith(d) and '/' not in k[len(d):]]
        return J(200,l) if l or not p else J(404,{})
    b=json.loads(r.post_data);cur=files.get(p)
    if cur is not None and b.get('sha')!=sha(cur):return J(409,{})
    if m=='DELETE':del files[p];return J(200,{})
    files[p]=base64.b64decode(b['content'])
    if mode['v']=='lost':return route.abort()
    return J(200,{'content':{'sha':sha(files[p])}})
bad=0;n=0
def ok(k,v,x=''):
    global bad,n;n+=1
    if not v:bad+=1;print('FAIL',k,x)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME)
    def dev(connect=True):
        c=b.new_context(viewport={'width':1280,'height':800});c.route('https://me.github.io/**',lambda r:r.fulfill(body=html,content_type='text/html'));c.route('https://api.github.com/**',h)
        g=c.new_page();g.on('pageerror',lambda e:ok('pageerror',False,str(e)));g.goto('https://me.github.io/e/');g.evaluate(MOCK)
        if connect:
            g.evaluate('()=>cloudConnect()');ok('repo guessed',g.input_value('#dlg input')=='me/roleplay-stories');g.fill('#dlg input[type=password]','github_pat_SECRET1');g.click('#dlg .primary');g.wait_for_function('()=>cloudOn()&&!cloudBusy')
        return g
    S='async()=>{clearTimeout(cloudTimer);await cloudSync();while(cloudBusy)await W(10);return cloudNote.state+" "+cloudNote.text}'
    mode['private']=False;g=dev(False);g.evaluate('()=>cloudConnect()');g.fill('#dlg input[type=password]','x');g.click('#dlg .primary');g.wait_for_timeout(200);ok('public refused','public' in g.inner_text('#dlg') and not g.evaluate('cloudOn()'));mode['private']=True;g.context.close()
    A=dev();ok('example not uploaded',not any(k.startswith('stories') for k in files),list(files))
    A.evaluate('async()=>{await say("Hello Marta äöü.");await idle();settings.maxWords=99;saveSettings()}');A.evaluate(S)
    ok('one story up',sum(k.startswith('stories/') for k in files)==1);ok('no secrets',not any(b'sk-test' in v or b'SECRET1' in v for v in files.values()))
    B=dev();r=B.evaluate('()=>[story.messages.length,story.messages[1]?.text,index.length,settings.maxWords]');ok('B has it',r==[3,'Hello Marta äöü.',1,99],r)
    B.evaluate('async()=>{await say("From B");await idle()}');B.evaluate(S);A.evaluate(S);ok('A gets B',A.evaluate('story.messages.length')==5)
    l=len(log);A.evaluate(S);ok('idle = 2 reads',[x[0] for x in log[l:]]==['GET','GET'],log[l:])
    # conflict
    A.evaluate('async()=>{await say("A1");await idle()}');A.evaluate(S);B.evaluate('async()=>{await say("B1");await idle();await say("B2");await idle()}');B.evaluate(S)
    ok('asks','Changed on two devices' in B.inner_text('#dlg') and B.input_value('#dlg select')=='mine');B.select_option('#dlg select','both');B.click('#dlg button.primary');B.evaluate(S)
    ok('both kept',B.evaluate('index.length')==2 and sum(k.startswith('stories/') for k in files)==2,list(files));A.evaluate(S);ok('A sees both and mine won',sorted(A.evaluate('index.map(x=>loadStory(x.id).messages.length)'))==[7,9],A.evaluate('index.map(x=>loadStory(x.id).messages.length)'))
    # a fresh story goes up as a story of its own and arrives complete
    if 'runFresh' in html:
        k0=len([k for k in files if k.startswith('stories/')]);oid=A.evaluate('story.id');before=files['stories/'+oid+'.json']
        A.evaluate('''async()=>{R.fresh=b=>{const y=b.messages[0].content,u=b.messages[1].content;if(u.includes('AS A WHOLE'))return {summary:'FRESHSUM',facts:[],here:[],new_people:[],problems:['TIME']};const ids=/Write new records for these \\d+: (.*)\\.\\n/.exec(u)[1].match(/\\b[CN]\\d+\\b/g);return {people:ids.map(id=>({id,card:'CARD',past:{text:'P',from:['M1']},memories:[],old:{},problems:[]}))}};await runFresh(story,2);$('#dlg').close()}''')
        fid=A.evaluate('story.id');A.evaluate(S);B.evaluate(S);ok('fresh story up',fid!=oid and len([k for k in files if k.startswith('stories/')])==k0+1);ok('original file untouched',files['stories/'+oid+'.json']==before)
        q='id=>{const s=loadStory(id);return s&&JSON.stringify([s.summary,s.past,s.renewed,s.characters,s.messages.length])}';ok('arrives complete',B.evaluate(q,fid)==A.evaluate(q,fid) and 'FRESHSUM' in (B.evaluate(q,fid) or ''))
        for g in (A,B):g.evaluate('([f,o])=>{openStory(o);removeStory(f);const c=readJSON(K.cloudState,{});if(c[f]){c[f].gone=true;store.set(K.cloudState,JSON.stringify(c))}}',[fid,oid])
        A.evaluate(S);B.evaluate(S)
    # lost answer
    mode['v']='lost';A.evaluate('async()=>{await say("L");await idle()}');x=A.evaluate(S);ok('lost shown',x.startswith('bad'),x);mode['v']='ok';A.evaluate('async()=>{await say("L2");await idle()}');A.evaluate(S);ok('no false conflict',not A.evaluate("()=>$('#dlg').open") and A.evaluate('cloudNote.state')=='ok',A.evaluate('cloudNote'))
    B.evaluate(S)
    # 404 and 401 delete nothing
    for m in('404','401'):
        mode['v']=m;x=A.evaluate(S);ok(m+' safe',A.evaluate('index.length')==2 and x.startswith('bad'),x)
    mode['v']='ok';A.evaluate(S)
    # unreadable local story must not delete the cloud copy
    k=len(files);A.evaluate("()=>{const id=index[1].id;localStorage.removeItem(K.story(id));delete mem[K.story(id)];cache.delete(id);saveIndex()}");A.evaluate(S);ok('lost local comes back',len(files)==k and A.evaluate('index.filter(x=>loadStory(x.id)).length')==2)
    # delete
    A.evaluate('()=>showStories()');A.click('#dlg .danger');A.click('#dlg .primary');A.evaluate(S);ok('deleted in cloud',sum(k.startswith('stories/') for k in files)==1,list(files));B.evaluate(S);ok('deleted on B',B.evaluate('index.length')==1)
    # run in progress on B while A pushes
    A.evaluate('async()=>{await say("again");await idle()}');A.evaluate(S);r=B.evaluate('async()=>{D.narr=400;const p=say("mid");await W(80);await cloudSync();const st=cloudNote.state;await p;await idle();return [st,story.messages.at(-2).text]}');ok('no replace mid reply',r[1]=='mid',r)
    B.evaluate(S);ok('then asks',B.evaluate("()=>$('#dlg').open"))
    ok('export clean',B.evaluate("()=>!exportText([{...story,title:'github_pat_SECRET1'}],[],true).includes('SECRET1')"))
    B.evaluate("()=>{$('#dlg').close();showStories()}");B.screenshot(path='/tmp/rpe-s1.png')
    # GitHub answers with a list that is a moment old: nothing may go back or disappear
    files.clear();A.context.close();B.context.close();A=dev();A.evaluate('async()=>{await say("One");await idle()}');A.evaluate(S);old=dict(files)
    A.evaluate('async()=>{await say("Two");await idle()}');A.evaluate(S);mode['list']=old;A.evaluate(S);ok('old list: story stays',A.evaluate('story.messages.length')==5,A.evaluate('story.messages.length'))
    A.evaluate('async()=>{const s=normStory(JSON.parse(snapshot(story)));s.id=uid();s.title="Second";addStory(s);save(s)}');mode['list']=None;k=dict(files);A.evaluate(S);mode['list']=k;A.evaluate(S);ok('old list: new story stays',A.evaluate('index.length')==2);mode['list']=None;A.evaluate(S);ok('old list: calm afterwards',A.evaluate('cloudNote.state')=='ok' and A.evaluate('index.length')==2)
    # deleted while a sync is under way
    r=A.evaluate("""async()=>{story.title='Gone';save();const id=story.id,f=window.fetch;let go=0;window.fetch=async(u,o)=>{if(o?.method==='PUT'&&!go){go=1;const r=await f(u,o);showStories();$('#dlg .danger').click();await W(30);$('#dlg .primary').click();await W(30);return r}return f(u,o)};clearTimeout(cloudTimer);await cloudSync();while(cloudBusy)await W(10);window.fetch=f;return id}""")
    A.evaluate("()=>$('#dlg').close()");A.evaluate(S);A.evaluate(S);ok('deleted during a sync stays deleted',not A.evaluate('id=>index.some(x=>x.id===id)',r) and not any(r in x for x in files),list(files))
    # a scenario changed here, other settings changed there
    A.evaluate("()=>{templates=[{id:'t1',name:'Inn',folder:'',at:1000,setup:toTemplate(story)}];saveTemplates()}");A.evaluate(S);B=dev();ok('B has the scenario',B.evaluate('templates.length')==1)
    B.evaluate("()=>{settings.maxWords=77;saveSettings()}");B.evaluate(S);A.evaluate("()=>{templates=[{...templates[0],name:'Better inn',at:2000},{id:'t2',name:'New',folder:'',at:2000,setup:toTemplate(story)}];saveTemplates()}");A.evaluate(S);A.evaluate(S);B.evaluate(S)
    for q in (A,B):ok('newer scenario wins',sorted(q.evaluate('templates.map(x=>x.name)'))==['Better inn','New'] and q.evaluate('settings.maxWords')==77,q.evaluate('[templates.map(x=>x.name),settings.maxWords]'))
    # two tabs in the same browser
    T=A.context.new_page();T.on('pageerror',lambda e:ok('pageerror T',False,str(e)));T.goto('https://me.github.io/e/');T.evaluate(MOCK);T.evaluate(S);c=T.evaluate('story.messages.length')
    A.evaluate('id=>{if(story.id!==id)openStory(id)}',T.evaluate('story.id'));A.evaluate('async()=>{await say("From tab one");await idle();flush();settings.maxWords=88;saveSettings();templates=[...templates,{id:"t3",name:"Third",folder:"",at:3000,setup:toTemplate(story)}];saveTemplates()}');A.evaluate(S);T.wait_for_timeout(150);T.evaluate(S)
    top=lambda:max(len(json.loads(v)['messages']) for x,v in files.items() if x.startswith('stories/'))
    ok('old tab does not overwrite the cloud',top()==c+2,(top(),c));ok('old tab follows',T.evaluate('[story.messages.length,settings.maxWords,templates.length]')==[c+2,88,3],T.evaluate('[story.messages.length,settings.maxWords,templates.length]'))
    T.evaluate("()=>{settings.theme='dark';saveSettings()}");A.wait_for_timeout(100);ok('settings survive both tabs',A.evaluate('settings.maxWords')==88 and A.evaluate("templates.length")==3)
    i=T.evaluate("()=>{const s=normStory(JSON.parse(snapshot(story)));s.id=uid();s.title='Made in tab two';addStory(s);return s.id}");A.wait_for_timeout(100);ok('new story shows in the other tab',A.evaluate('id=>index.some(x=>x.id===id)',i))
    A.evaluate("id=>removeStory(id)",i);T.wait_for_timeout(100);T.evaluate("()=>saveIndex()");ok('deleted story does not come back through the other tab',not A.evaluate("id=>readJSON(K.index,[]).some(x=>x.id===id)",i))
    T.evaluate("()=>{editing=story.messages[0].id;renderLog()}");A.evaluate('async()=>{await say("While you edit");await idle();flush()}');T.wait_for_timeout(100);ok('warns while editing','another tab' in T.inner_text('body'))
print(n,'cloud checks',bad,'failed')
sys.exit(1 if bad else 0)
