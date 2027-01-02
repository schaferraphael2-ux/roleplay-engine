# Plays random moves with random, partly broken answers and checks after every move that nothing is lost, leaked or inconsistent.
#   python3 stress_test.py [beta] [runs] [moves] [first seed]
import os,sys,shutil,tempfile
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
import ready
CHROME=next((x for x in ('/usr/bin/google-chrome','/usr/bin/chromium') if os.path.exists(x)),None)
nums=[int(x) for x in sys.argv[1:] if x.isdigit()]+[None]*3
RUNS,MOVES,SEED=nums[0] or 10,nums[1] or 60,nums[2] or 1
d=tempfile.mkdtemp(prefix='rpe-');shutil.copy('../beta/index.html' if 'beta' in sys.argv else '../index.html',d+'/index.html')
MOCK=open('mock.js').read()+"\n;{const o=story.id;const s=normStory("+open('story.json').read()+");s.id=uid();addStory(s);removeStory(o);story=null;openStory(s.id);}"
PLAY=r'''async([seed,moves])=>{
 let a=seed*7919+13;const rnd=()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},R1=n=>Math.floor(rnd()*n),pick=l=>l[R1(l.length)],ch=p=>rnd()<p;
 const bad=[],log=[],beta=typeof SWITCHES!=='undefined';let n=0,W0=0;const fail=(k,x)=>{if(bad.length<6)bad.push([k,String(typeof x==='string'?x:JSON.stringify(x)).slice(0,700),log.slice(-6).join(' > ')])};
 const word=()=>pick(['bridge','lamp','letter','horse','river','coat','bell','garden','ladder','mirror','stone','candle'])+(n++);
 const names=()=>story.characters.length?story.characters.map(c=>c.name):['Somebody'],some=()=>names().filter(()=>ch(.4)),J=x=>JSON.stringify(x);
 const broken=()=>pick(['','no json','{"a":','null','[]','{}','{"changed":"maybe"}']);
 story.user.secret='SECRETXX hidden thing in the cellar';story.user.abilities='ABILXX';story.user.card='CARDXX, 30';story.director.on=true;story.director.pace='lively';settings.summaryEvery=6;settings.maxWords=60;
 if(beta){settings.lifeEvery=4;settings.memoryMax=12;settings.bondEvery=4;settings.learnAuto=false;story.user.powers=[readPower({name:'Pact',rules:'RULEXX',base:2})]}
 save();if(typeof NET_WAIT!=='undefined')NET_WAIT=5;
 const maybe=f=>()=>ch(.06)?broken():f();
 R.scene=maybe(()=>ch(.3)?{changed:true,place:ch(.6)?'Place '+word():null,date:ch(.2)?pick(['Sunday, 11 September 1994','Monday, 12 September 1994','tomorrow','2 Oct']):null,time:pick(['11:00','15:30','late evening',null]),comes_along:some(),present:ch(.4)?[{name:pick([...names(),'New '+word()]),who:'guard'}]:[],leaves:ch(.2)?some():[],first_words_there:'',reacts:some()}:{changed:false,reacts:some()});
 R.char=maybe(()=>({intent:'wants '+word(),action:ch(.5)?'moves the '+word():'',speaks_to:'',spoken_points:ch(.8)?['I saw the '+word()+', friend.']:[],mood:'calm'}));
 R.narr=()=>ch(.04)?'':pick(names())+' moves the '+word()+'. "I saw the '+word()+', friend."';
 R.check=maybe(()=>ch(.3)?{ok:false,problems:['x'],corrected_text:'Corrected '+word()+'. "All right," someone says and sits down near the wall again.'}:{ok:true,problems:[],corrected_text:''});
 R.arch=maybe(()=>({facts:ch(.5)?[{text:'The '+word()+' belongs to the '+word(),sure:ch(.8)}]:[],knowledge:ch(.7)?[{who:some(),text:'The '+word()+' was moved near the '+word(),sure:ch(.8)}]:[],updates:beta&&ch(.35)?[{ids:[pick(['K','F'])+(1+R1(9)),pick(['K','F'])+(1+R1(9))],text:ch(.3)?'':'Now '+word(),sure:ch(.85)}]:[],goals_done:ch(.1)?[pick(names())]:[],people:beta&&ch(.25)?[{who:pick(names()),name:pick(['Vic '+word(),'the '+word()+' man',...names()]),kind:pick(['real','called']),same_as:ch(.3)?pick(names()):'',sure:ch(.8)}]:[],scene:ch(.25)?{place:ch(.4)?'Room '+word():null,time:ch(.4)?pick(['12:10','16:45']):null,enter:ch(.4)?[pick([...names(),'Visitor '+word()])]:[],leave:ch(.3)?[pick(names())]:[],sure:ch(.8)}:{},powers:ch(.3)?[{power:'Pact',gives:ch(.4)?[{name:'Skill '+word(),level:pick(['B','A','x']),kind:pick(['ability','knowledge'])}]:undefined,event:pick(['start','start','done','broken','other','once','spend','what']),entry:1+R1(3),who:pick(names()),what:'gives the '+word(),size:pick(['small','medium','big','odd']),sure:ch(.8)}]:[]}));
 R.bond=maybe(()=>ch(.6)?{changed:true,relationship:'Feels '+word(),change:'since the '+word(),goal:ch(.3)?'Find the '+word():'',others:[{name:pick(names()),relationship:'About '+word(),change:'c'}],voice:'Slow '+word(),opponent:pick(['no','rival','enemy',null]),match:pick(['weaker','even','stronger','x'])}:{changed:false,opponent:pick(['no','enemy'])});
 R.life=maybe(()=>({happened:ch(.8),what:'Someone found a '+word(),goal:ch(.2)?'New '+word():'',opponent:pick(['no','rival','enemy','enemy','?']),match:pick(['weaker','even','stronger','']),step:pick(['gain','gain','loss','none']),gain:ch(.9)?'owns a '+word()+(ch(.05)?' ABILXX RULEXX':''):'',why:ch(.9)?'lost the '+word():'',merged:ch(.5)?'owns both '+word():''}));
 R.sum=b=>b.messages[0].content.startsWith('You condense')?(ch(.1)?broken():{entries:['Merged '+word(),'Merged '+word()]}):'Summary '+word();
 if(typeof DIRECTOR_WAIT!=='undefined'){DIRECTOR_WAIT.event=8;DIRECTOR_WAIT.now=20;D.dir=ch(.4)?R1(60):0}
 R.dir=maybe(()=>({fits:ch(.8),event:'A '+word()+' falls.',arc:'Arc '+word(),threads:['T '+word()],next:['N '+word()]}));
 R.aside=()=>'WHO: '+(some().join(', ')||'nobody')+'\n\nElsewhere a '+word()+' burns.';R.brk=()=>ch(.1)?'No mark here.':'It shakes near the '+word()+'.\n===ARRIVAL===\nWarm air and a '+word()+'.';
 R.other=b=>b.messages[0].content.startsWith('You carry out')?(ch(.1)?broken():{entries:[1,2,3].map(n=>({entry:n,gives:ch(.7)?[{name:'Gift '+word(),level:'B'}]:[],later:ch(.2)}))}):b.messages[0].content.startsWith('You prepare')?(ch(.1)?broken():{title:'World '+word(),setting:'A world of '+word(),canon:false,date:'Day 1',time:'noon',place:'Place '+word(),user:{name:'x'},characters:[{name:'Native '+word(),card:'Native person with a rather long description so that it counts as a card',in_first_scene:ch(.7)}],facts:['The '+word()+' is holy']}):{ideas:[]};
 window.ask=async(t,o,i)=>i!=null?'typed '+word():ch(.85);window.download=()=>{};
 const F=window.fetch;window.fetch=async(u,o)=>{if(ch(.02))throw new Error('net');return F(u,o)};
 const canon=x=>JSON.stringify(x,(k,v)=>k==='checking'||k==='from'&&v&&v.text!==undefined||k==='updatedAt'||k==='fresh'&&!v||k==='deaf'&&!v.length||k==='bonded'&&v&&!Object.keys(v).length?undefined:v&&typeof v==='object'&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().filter(q=>v[q]!==undefined).map(q=>[q,v[q]])):v);
 const ord=l=>[...(l||[])].sort((x,y)=>canon(x)<canon(y)?-1:1);const world=s=>canon({sc:s.scene,f:ord(s.facts),c:s.characters.map(({quiet,goalDone,...c})=>({...c,knowledge:ord(c.knowledge),bonds:ord(c.bonds)})),u:s.user,p:s.director.plan,w:s.world,un:s.universes});
 const wait=async()=>{for(let i=0;i<900&&(run||background.size);i++)await W(5);if(run||background.size)fail('never finishes',[!!run,background.size])};
 const check=k=>{const s=story;
  for(const c of calls.splice(0)){const t=c.sys+c.usr;if(/undefined|\[object Object\]|NaN/.test(t))fail('broken prompt '+c.k,/.{60}(undefined|\[object Object\]|NaN).{60}/s.exec(t)?.[0]||t.slice(0,100));
   if(/SECRETXX/.test(t)&&c.k!=='narr')fail('secret in '+c.k,t.slice(0,80));if(/THOUGHTXX/.test(t)&&!['narr'].includes(c.k))fail('thought in '+c.k,t.slice(0,80));if(/RULEXX|ABILXX/.test(t)&&!['narr','check','dir','arch'].includes(c.k)&&!(c.k==='life'&&c.sys.includes('HOW STRONG'))&&!c.sys.startsWith('You carry out the rules of a power'))fail('power in '+c.k,t.slice(0,80));if(/\[\[|\]\]/.test(t))fail('marks in '+c.k,/.{50}(\[\[|\]\]).{50}/s.exec(t)?.[0]);
   if(c.k==='char'){const me=/YOUR CHARACTER: (.+)/.exec(c.sys)?.[1],x=s.characters.find(y=>y.name===me);if(x)for(const o of s.characters)if(o!==x)for(const m of s.messages.slice(-8))if(m.role==='story'&&!m.witnesses.includes(x.id)&&m.text.length>25&&c.usr.includes(m.text))fail('saw what they could not',[me,m.text])}}
  if(typeof isFoe!=='undefined')for(const c of s.characters){if(/ABILXX|RULEXX/.test(J([c.growth,c.foe])))fail('leak into an opponent',c.growth);if(c.growth&&!c.growth.length)fail('empty growth','');const ids=[];const w=l=>arr(l).forEach(e=>{ids.push(e.id);w(e.parts)});w(c.growth);if(new Set(ids).size<ids.length)fail('double gain',c.growth);for(const g of s.suggestions)if(g.type==='grow'&&g.charId===c.id&&g.status==='accepted'&&!ids.includes(g.refId))fail('gain lost',[g,c.growth])}
  const rt=normStory(JSON.parse(JSON.stringify(s)));if(canon(rt)!==canon(s)){const A=JSON.parse(canon(s)),B=JSON.parse(canon(rt));const q=Object.keys({...A,...B}).filter(q=>J(A[q])!==J(B[q]));let i=0;const p=J(A[q[0]])||'',o=J(B[q[0]])||'';while(p[i]===o[i]&&i<p.length)i++;fail('changes when saved: '+q,[p.slice(Math.max(0,i-120),i+80),o.slice(Math.max(0,i-60),i+80)])}
  const dup=(l,w)=>{const x=l.map(y=>y.id);if(new Set(x).size<x.length)fail('double id in '+w,x.filter((y,i)=>x.indexOf(y)!==i))};dup(s.messages,'messages');dup(s.characters,'characters');dup(s.facts,'facts');s.characters.forEach(c=>dup(c.knowledge,'knowledge'));
  if(!s.scene||s.characters.some(c=>typeof c.present!=='boolean'))fail('scene',s.scene);if(s.messages.some(m=>m.checking))fail('still checking','');if(s.messages.slice(0,-1).some(m=>m.versions&&!0)&&!s.messages.at(-1).aside)fail('old versions kept',s.messages.map(m=>!!m.versions));
  for(const g of s.suggestions)if(!s.messages.some(m=>m.id===g.msgId))fail('entry without message',g);
  if(k!=='quick'){const t=toTemplate(s);if(t.messages.length||t.suggestions.length||J(t).includes('undefined'))fail('scenario',t);if(document.querySelectorAll('#log article').length!==s.messages.length)fail('screen shows other messages',[document.querySelectorAll('#log article').length,s.messages.length])}
 };
 const M={
  send:async()=>{const s=story,b=world(s),l=s.messages.length;$('#input').value=pick(['"Look at the '+word()+'," I say.','I take the '+word()+'. ((THOUGHTXX '+word()+'))','I go to the '+word()+'.','"[[The '+word()+' is made of pure glass here.]]"','.']);if(ch(.1))$('#cheat').value='Somebody laughs.';await send();await wait();
    if(ch(.3)&&story===s&&s.messages.length===l+2){log.push('undo-all');deleteMessage(s.messages.at(-1));deleteMessage(s.messages.at(-1));const x=world(s);if(x!==b&&!s.suggestions.some(g=>0)){let i=0;while(x[i]===b[i])i++;fail('deleting both messages does not lead back',[b.slice(Math.max(0,i-160),i+120),x.slice(Math.max(0,i-60),i+120)])}}},
  skip:async()=>{await send('Some time passes.');await wait()},
  stop:async()=>{$('#input').value='I run to the '+word()+'.';for(const k of ['scene','char','narr','check','arch'])D[k]=R1(12);const p=send();await W(R1(60));stopAll();await p;D={};await wait()},
  fast:async()=>{for(const k of ['check','arch','bond','sum'])D[k]=15;$('#input').value='First '+word();const p=send();await W(25);$('#input').value='Second '+word();send();await p;await W(5);D={};await wait()},
  regen:async()=>{const m=story.messages.at(-1);if(m)await regenerate(m);await wait()},
  regenOld:async()=>{const m=pick(story.messages);if(m)await regenerate(m);await wait()},
  version:async()=>{if(!beta&&typeof showVersion==='undefined')return;const m=story.messages.at(-1);if(!m?.versions)return;const i=m.versions.indexOf(null),st=i?-1:1,b=world(story),t=m.text;showVersion(m,st);await wait();showVersion(story.messages.at(-1),-st);await wait();const x=world(story);if(story.messages.at(-1).text!==t)fail('version text',t);if(x!==b&&m.filed!==false&&story.messages.at(-1).filed){let i=0;while(x[i]===b[i])i++;if(m.filed)fail('switching there and back',[b.slice(Math.max(0,i-160),i+140),x.slice(Math.max(0,i-60),i+140)])}},
  del:async()=>{const m=pick(story.messages);if(m)deleteMessage(m);if(ch(.5)&&!$('#toast').hidden)$('#toast button')?.click()},
  undo:async()=>{if(!$('#toast').hidden)$('#toast button')?.click();await wait()},
  delUndo:async()=>{const m=pick(story.messages);if(!m||m.jump)return;const b=world(story),l=story.messages.length;deleteMessage(m);$('#toast button')?.click();if(world(story)!==b||story.messages.length!==l)fail('undo of deleting','')},
  sugs:async()=>{const l=[...document.querySelectorAll('.sugs button,.bond button')].filter(b=>/Accept|Reject|Undo/.test(b.textContent));if(l.length)pick(l).click()},
  people:async()=>{const c=pick(story.characters);if(c){c.present=!c.present;sceneCorrected('x')}},
  reload:async()=>{flush();const id=story.id,b=canon(story);cache.delete(id);story=null;if(!openStory(id))return fail('cannot be opened again',id);if(canon(story)!==b){const x=canon(story);let i=0;while(x[i]===b[i])i++;fail('reload changes the story',[b.slice(Math.max(0,i-100),i+80),x.slice(Math.max(0,i-60),i+80)])}},
  edit:async()=>{const m=pick(story.messages);if(!m)return;editing=m.id;renderLog();const e=document.querySelector('#log article textarea');if(e){e.value=ch(.5)?'"Edited '+word()+'."':e.value;const b=[...document.querySelectorAll('#log article button')].filter(x=>/^Save/.test(x.textContent));if(b.length)pick(b).click();await W(5);await wait()}editing=null;renderLog()},
  panel:async()=>{openTab(pick(['scene','facts','characters','settings']));renderPane()},
  busy:async()=>{for(const k of ['arch','bond','life','sum'])D[k]=R1(25);$('#input').value='Then '+word();const p=send();await p;await W(R1(20));const k=R1(4);log.push('busy'+k);
    if(k===0&&story.messages.length)deleteMessage(story.messages.at(-1));if(k===1&&story.messages.length){deleteMessage(story.messages.at(-1));await W(R1(10));$('#toast button')?.click()}if(k===2&&story.messages.at(-1))await regenerate(story.messages.at(-1));if(k===3){const m=pick(story.messages);if(m)deleteMessage(m)}
    await W(5);if(k===2&&!$('#toast').hidden&&ch(.5))$('#toast button')?.click();D={};await wait()},
  setup:async()=>{const b=canon(story);openSetup(story);for(const x of SETUP_STEPS)goStep(x[0]);closeSetup();if(canon(story)!==b)fail('opening the setup changes the story','')},
  copy:async()=>{const t=exportText([story]),r=readSave(t).stories[0];if(canon({...r,updatedAt:0})!==canon({...story,updatedAt:0}))fail('export and load differ','')},
  damaged:async()=>{const o=JSON.parse(JSON.stringify(story)),spots=[];const walk=(v,d)=>{if(v&&typeof v==='object')for(const k of Object.keys(v)){spots.push([v,k]);walk(v[k],d+1)}};walk(o,0);
    for(let i=0;i<1+R1(6);i++){const [v,k]=pick(spots);v[k]=pick([null,undefined,'x',5,-1,[],{},[null],true,['a',{}]])}
    let r;try{r=normStory(JSON.parse(JSON.stringify(o)))}catch(e){if(/not a story/.test(e.message))return;return fail('damaged save cannot be read',e.stack)}
    r.id=uid();const c=canon(r),q=normStory(JSON.parse(JSON.stringify(r)));if(canon(q)!==c){const z=canon(q);let i=0;while(z[i]===c[i])i++;fail('damaged save not settled',[c.slice(Math.max(0,i-90),i+60),z.slice(Math.max(0,i-60),i+60)])}
    const old=story.id;try{addStory(r);openStory(r.id);renderPane();const m=story.messages;if(m.length)scenePrompt(story,m.slice(0,-1),m.at(-1));for(const c of story.characters)charactersPrompt(story,c,m.slice(0,-1),m.at(-1)||null,[]);$('#input').value='Go on.';D={};await send();await wait();calls.length=0;removeStory(r.id);story=null;openStory(old)}catch(e){fail('damaged save cannot be opened',e.stack);story=null;removeStory(r.id);openStory(old)}},
  tidy:async()=>{if(typeof removeDuplicates==='function')removeDuplicates(story)},
 };
 if(beta)Object.assign(M,{
  fork:async()=>{const s=story,m=pick(s.messages);if(!m)return;const b=canon(s);branchAt(m);await wait();if(story===s)return;if(canon(s)!==b)fail('branching changes the original','');if(ch(.5)){openStory(s.id)}},
  aside:async()=>{await writeAside('w',ch(.3)?story.characters.filter(c=>!c.present).slice(0,1).map(c=>c.id):[],null);await wait()},
  travel:async()=>{const s=story,back=s.universes.length&&ch(.5)?pick(s.universes).id:'',b=canon(s),br=ch(.5);await travel({text:'w',scenario:null,back,along:present(s).filter(()=>ch(.4)).map(c=>c.id),keepPowers:ch(.6),narrated:ch(.7),wish:'',branch:br});await wait();if(br&&story!==s){const q=JSON.parse(canon(s)),z=JSON.parse(b);delete q.totalCost;delete z.totalCost;if(J(q)!==J(z))fail('travelling changes the original','')}},
  switches:async()=>{const k=pick(Object.keys(SWITCHES));if(k!=='jsonMode'){settings[k]=!settings[k];saveSettings();renderAll();log.push(k+'='+settings[k])}},
 });
 const keys=[...Object.keys(M),'send','send','send','send','regen','version','version'];
 for(let i=0;i<moves;i++){const k=pick(keys);log.push(k);clearErrors();try{await M[k]()}catch(e){fail('crash in '+k,e.stack||e.message)}check(k);if(bad.length>3)break;if(story.messages.length>70||index.length>8){const id=story.id;for(const x of [...index])if(x.id!==id&&index.length>3)removeStory(x.id);if(story.messages.length>70){story.messages.splice(0,40).forEach(m=>{story.suggestions=story.suggestions.filter(g=>g.msgId!==m.id)});renderAll()}}}
 return {bad,done:log.length,messages:story.messages.length};}'''
total=0;kinds={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME)
    for seed in range(SEED,SEED+RUNS):
        c=b.new_context();g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)[:400]));g.goto('file://'+d+'/index.html');g.evaluate(MOCK)
        try:r=g.evaluate(PLAY,[seed,MOVES])
        except Exception as e:r={'bad':[['EXC',str(e)[:600],'']],'done':0}
        total+=r['done']
        for k,x,l in r['bad']+[['page error',e,''] for e in er]:
            kinds.setdefault(k,[]).append((seed,x,l))
        c.close()
print(total,'random moves,',sum(map(len,kinds.values())),'problems of',len(kinds),'kinds')
for k,v in kinds.items():print('\n##',k,'x',len(v),'e.g. seed',v[0][0],'\n  ',v[0][1],'\n   after:',v[0][2])
sys.exit(1 if kinds else 0)
