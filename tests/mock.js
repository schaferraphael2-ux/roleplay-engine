
window.calls=[];window.R={};window.D={};
window.fetch=async(u,o)=>{ if(!o) throw new Error('x'); const b=JSON.parse(o.body), sys=b.messages[0].content, usr=b.messages[1]?.content||'';
 const k=sys.startsWith('You track')?'scene':sys.startsWith('You play')?'char':sys.startsWith('You are the narr')?'narr':sys.startsWith('You check')?'check':sys.startsWith('You are the dir')?'dir':sys.startsWith('You keep')?'arch':sys.startsWith('You maintain')?'sum':sys.startsWith('You judge')?'bond':sys.startsWith('You write the open')?'open':'other';
 calls.push({k,sys,usr}); const def={scene:{changed:false,reacts:['Ron']},char:{intent:'x',action:'nods',spoken_points:['Hi there']},narr:'Ron nodded and ate more bacon at the table.',check:{ok:true,problems:[],corrected_text:''},arch:{facts:[],knowledge:[],scene:{}},open:'The train rolled on. A glass broke.',sum:'SUMMARY',bond:{changed:false,relationship:'',change:'',goal:''},dir:{fits:true,event:'An owl drops a red letter.',arc:'PLAN'+calls.length,threads:['T1','T2'],next:['N1']}};
 let r=R[k]; if(typeof r==='function') r=r(b); r=r??def[k]; if(D[k]) await new Promise(z=>setTimeout(z,typeof D[k]==='function'?D[k]():D[k]));
 return new Response(JSON.stringify({choices:[{message:{content:typeof r==='string'?r:JSON.stringify(r)},finish_reason:'stop'}],usage:{cost:0.0001,prompt_tokens:1000,completion_tokens:100}}),{status:200});};
window.W=ms=>new Promise(z=>setTimeout(z,ms)); window.idle=async()=>{for(let i=0;i<400&&(run||background.size);i++)await W(10)};
window.say=async t=>{$('#input').value=t; await send();};
store.set(K.key,'sk-test-123456789');
