const $=id=>document.getElementById(id);
const paths={
 sliders:'M3 7h3m5 0h10M3 17h10m5 0h3 M6 7a2.5 2.5 0 1 0 5 0 2.5 2.5 0 1 0-5 0M13 17a2.5 2.5 0 1 0 5 0 2.5 2.5 0 1 0-5 0',
 bookmark:'M6 3h12a1 1 0 0 1 1 1v17l-7-5-7 5V4a1 1 0 0 1 1-1z',
 grid:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
 undo:'M9 5 3 11l6 6M3 11h11q7 0 7 8',redo:'M15 5l6 6-6 6m6-6H10q-7 0-7 8',
 download:'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
 genre:'M3 10v4m4-8v12m5-15v18m5-14v10m4-7v4',
 music:'M9 17V5l12-2v12M9 17a3.5 3 0 1 1-7 0 3.5 3 0 1 1 7 0m12-2a3.5 3 0 1 1-7 0 3.5 3 0 1 1 7 0',
 tempo:'M4 21 9 3h6l5 18H4zM10 16 21 5M6 16h12',
 down:'m6 9 6 6 6-6',dice:'M6 3h12q3 0 3 3v12q0 3-3 3H6q-3 0-3-3V6q0-3 3-3M8 8h.1m7.9 0h.1M12 12h.1M8 16h.1m7.9 0h.1',
 orbit:'M2 12a10 10 0 1 0 20 0 10 10 0 1 0-20 0M6 12a6 6 0 1 0 12 0 6 6 0 1 0-12 0M12 12h.01',
 motion:'M2 8q2-4 5 0t5 0 5 0 5 0M2 15q2-4 5 0t5 0 5 0 5 0',
 layers:'M2 7 12 2l10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',
 pen:'m4 16 13-13 4 4L8 20l-5 1zM14 6l4 4',
 Chords:'M4 4h16q1 0 1 1v14H3V5q0-1 1-1M9 4v15m6-15v15M8 4v8h2V4m4 0v8h2V4',
 Bass:'M2 12q5-17 10 0t10 0M2 18q5-17 10 0t10 0',
 Drums:'M3 10v9q9 5 18 0v-9q-9-5-18 0 9 5 18 0M6 11l8-9M13 11l8-8M3 11l5 9 4-7 4 7 5-9',
 lock:'M5 10h14v11H5zM8 10V7a4 4 0 1 1 8 0v3M12 15v2',
 open:'M5 10h14v11H5zM8 10V7a4 4 0 1 1 8 0M12 15v2',
 refresh:'M20 5v5h-5m5 0a8 8 0 0 0-15-2M4 19v-5h5m-5 0a8 8 0 0 0 15 2',
 start:'M5 5v14M19 5 8 12l11 7z',play:'M6 4v16l14-8z',pause:'M6 5h4v14H6zM14 5h4v14h-4z',stop:'M5 5h14v14H5z',
 volume:'M3 9h4l5-4v14l-5-4H3zM16 8q4 4 0 8m3-11q7 7 0 14',
 mute:'M3 9h4l5-4v14l-5-4H3zM16 9l6 6m-6 0 6-6',
 Voice:'M8 6a4 4 0 1 1 8 0v5a4 4 0 1 1-8 0zM5 10v1a7 7 0 0 0 14 0v-1M12 18v4M8 22h8',
 help:'M2 12a10 10 0 1 0 20 0 10 10 0 1 0-20 0M9 9a3 3 0 1 1 4 3l-1 1v1m0 3h.01',
 close:'M6 6l12 12M6 18 18 6'
};
paths.Melody=paths.music;
function icon(k){
  const solid=['play','stop','pause','start'].includes(k);
  return '<svg viewBox="0 0 24 24" fill="'+(solid?'currentColor':'none')+'" stroke="currentColor" stroke-width="'+(k==='dice'?2.35:1.75)+'" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+paths[k]+'"/></svg>';
}
document.querySelectorAll('[data-i]').forEach(i=>i.innerHTML=icon(i.dataset.i));
const glyph=k=>'<i>'+icon(k)+'</i>';
const colors=['#b497ff','#62dfd0','#ffb76a','#fc87af','#8bb7ff'];
const clamp=(v,min,max)=>Math.max(min,Math.min(max,v));
const clone=structuredClone;
let toastTimer;
function notify(msg){
  $('toast').textContent=msg;
  clearTimeout(toastTimer);
  toastTimer=setTimeout(()=>$('toast').textContent='',2500);
}
function read(key,fallback){
  try{return JSON.parse(localStorage.getItem('forma2.'+key))??fallback;}catch{return fallback;}
}
function store(key,obj){
  try{localStorage.setItem('forma2.'+key,JSON.stringify(obj));return true;}
  catch{notify('Local storage unavailable. Export to keep this idea.');return false;}
}
let state=read('session',initial()), library=read('library',[]), score=compose(state);
const past=[],future=[];
function remember(){
  past.push(clone(state)); if(past.length>80)past.shift();
  future.length=0;
}
function change(fn){
  remember();fn();render();
}
function travel(from,to){
  if(!from.length)return;
  to.push(clone(state));state=from.pop();render();
}
$('undo').onclick=()=>travel(past,future);
$('redo').onclick=()=>travel(future,past);

// Schedule on the audio clock. Tempo and seek changes re-anchor the phase.
let ctx,graph,timer,playing=false,origin=0,beat=0,unit=0,next=0;
function current(){
  return playing?((ctx.currentTime-origin)/unit+16)%16:beat;
}
function schedule(){
  const now=ctx.currentTime;
  while(origin+next*unit/4<now+.115){
    const t=origin+next*unit/4;
    if(t>=now-.035){
      score.tracks.forEach(({notes},i)=>{
        if(state.tracks[i].mute)return;
        for(const n of notes) if(n.step===next%64)
          graph.hit(i,n,Math.max(now,t+(n.t-n.step/4)*unit),n.d*unit,state.tracks[i].patch);
      });
    }
    next++;
  }
}
function silence(){
  clearInterval(timer);
  if(!graph)return;
  const old=graph;
  old.out.gain.setTargetAtTime(0,ctx.currentTime,.009);
  setTimeout(()=>old.out.disconnect(),80);
  graph=null;
}
function start(at){
  silence();
  graph=bus(ctx,state,$('volume').value/100);
  unit=60/state.bpm;
  origin=ctx.currentTime+.035-at*unit;
  next=Math.round(at*4);
  playing=true;
  schedule();timer=setInterval(schedule,25);transport();
}
async function toggle(){
  if(playing){
    beat=Math.round(current()*4)%64/4;playing=false;silence();transport();return;
  }
  ctx ||= new AudioContext();
  await ctx.resume();
  start(beat);
}
function jump(at){
  beat=at;
  if(playing)start(at);
  transport();
}
$('play').onclick=toggle;
$('restart').onclick=()=>jump(0);
$('stop').onclick=()=>{playing=false;silence();jump(0)};
$('seek').onclick=e=>jump(clamp(Math.floor((e.clientX-$('seek').getBoundingClientRect().left)/$('seek').clientWidth*64),0,63)/4);
function transport(){
  $('play').innerHTML=glyph(playing?'pause':'play');
  $('play').setAttribute('aria-label',playing?'Pause':'Play');
  tick(true);
}
function tick(force=false){
  const t=current(), step=Math.floor(t*4);
  $('time').textContent=[Math.floor(step/16)+1,Math.floor(step%16/4)+1,step%4+1].join('.');
  $('cursor').style.left=$('line').style.left=(t/16*100)+'%';
  $('line').hidden=!playing&&!beat;
  if(force||playing)waveform($('wave'),score.tracks,t/16);
  const p=position(state,t*4);
  $('cross').style.left=p.x*100+'%';$('cross').style.top=(1-p.y)*100+'%';
}
function animate(){
  if(playing)tick();
  requestAnimationFrame(animate);
}
let lastVolume=75;
$('volume').oninput=()=>{
  const v=+$('volume').value;
  if(graph)graph.out.gain.setTargetAtTime(v/100,ctx.currentTime,.01);
  $('volumeToggle').innerHTML=glyph(v?'volume':'mute');slider('volume');
};
$('volumeToggle').onclick=()=>{
  const v=+$('volume').value;
  if(v) lastVolume=v;
  $('volume').value=v?0:lastVolume;$('volume').oninput();
};

const options=(names,selected)=>names.map((n,i)=>'<option value="'+i+'" '+(selected===i?'selected':'')+'>'+n+'</option>').join('');
function picker(id,names){
  const el=$(id),label=document.createElement('span');
  el.innerHTML=options(names,0);el.before(label);
  return v=>{el.value=v;label.textContent=names[v]};
}
const setStyle=picker('style',styles.map(g=>g.name));
const setKey=picker('key',['minor','major'].flatMap(mode=>keys.map(n=>n+' '+mode)));
const random=n=>Math.floor(Math.random()*n);
function reroll(i){
  const t=state.tracks[i];
  if(t.lock)return;
  // Avoid rerolls with an identical rhythm and pitch sequence.
  const signature=()=>compose(state).tracks[i].notes.map(n=>n.step+':'+n.n).join(',');
  const previous=signature();
  t.edits={};t.taps=null;
  t.seed+=1+random(29);
  if(i===0&&!state.tracks.filter((_,j)=>j!==0&&j!==3).some(t=>t.lock || Object.keys(t.edits).length)){
    const choices=progressions.filter(p=>String(p)!==String(state.degrees));
    state.degrees=[...choices[random(choices.length)]];
  }
  for(let tries=0; tries<10 && signature()===previous; tries++) t.seed++;
}
function generate(){
  if(state.tracks.every(t=>t.lock))return notify('Unlock a track to generate a variation.');
  change(()=>{
    const a=['Opal','Midnight','Electric','Velvet','Distant','Amber','Lunar','Slow','Violet','Glass','Ocean','After','Neon','Hidden','Silver','Solar'];
    const b=['Echo','Drift','Pulse','Mirage','Circuit','Transit','Bloom','Signal','Drive','Light','Current','Tide','Motion','Hours','Rain','Heat'];
    state.name=a[random(a.length)]+' '+b[random(b.length)];
    for(const i of [1,2,3,4,0])reroll(i);
  });
}
$('generate').onclick=generate;
$('style').onchange=e=>change(()=>{
  state.style=+e.target.value;
  const g=styles[state.style];
  state.bpm=g.bpm;state.swing=g.swing;
  state.tracks.forEach((t,i)=>{if(!t.lock)t.patch=g.sounds[i]});
});
$('key').onchange=e=>change(()=>{
  const key=+e.target.value%12,major=+e.target.value>=12;
  const old=OT.SCALES[state.major?'major':'minor'].st;
  const scale=OT.SCALES[major?'major':'minor'].st;
  for(const track of state.tracks.filter((_,i)=>i!==3)) for(const group of Object.values(track.edits)){
    for(const note of group){
      const deg=old.indexOf(OT.mod(note.n-state.key,12));
      note.n+=key-state.key+(deg<0?0:scale[deg]-old[deg]);
    }
  }
  state.key=key;state.major=major;
});
$('tempo').onchange=e=>change(()=>state.bpm=clamp(Math.round(+e.target.value||state.bpm),60,200));
$('drift').onclick=()=>change(()=>state.drift=!state.drift);
function slider(id){
  const el=$(id);
  el.style.setProperty('--value',(el.value-el.min)/(el.max-el.min)*100+'%');
  if($(id+'Value'))$(id+'Value').textContent=el.value+'%';
}
for(const id of ['swing','space']){
  let moving=false;
  $(id).oninput=e=>{
    if(!moving)remember();moving=true;
    state[id]=+e.target.value;slider(id);refresh();
  };
  $(id).onchange=()=>{moving=false;render()};
}
function relative(e,el){
  const r=el.getBoundingClientRect();
  return {x:clamp((e.clientX-r.left)/r.width,0,.99999),y:clamp(1-(e.clientY-r.top)/r.height,0,.99999)};
}
function gesture(el,begin,move,end){
  el.onpointerdown=e=>{
    if(e.button!==0||!e.isPrimary)return;
    el.setPointerCapture(e.pointerId);begin();move(relative(e,el));
  };
  el.onpointermove=e=>{if(el.hasPointerCapture(e.pointerId))move(relative(e,el))};
  el.onlostpointercapture=end;
}
function morph({x,y}){
  state.x=clamp(x,.035,.965);state.y=clamp(y,.04,.96);
  refresh();landscape($('art'),state.x,state.y);
}
gesture($('pad'),remember,morph,render);
$('pad').onkeydown=e=>{
  const delta={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,1],ArrowDown:[0,-1]}[e.key];
  if(delta){e.preventDefault();remember();morph({x:state.x+delta[0]*.05,y:state.y+delta[1]*.05});render()}
};
function sequence(){
  const bank=harmony(state);
  $('sequence').innerHTML='<div class="row ruler"><small>4 bars</small><div class="bars">'+state.degrees.map((d,b)=>
    '<label><small>'+(b+1)+'</small>'+bank[d].name+glyph('down')+'<select aria-label="Chord '+(b+1)+'" id="ch'+b+'">'+options(bank.map(c=>c.name),d)+'</select></label>'
  ).join('')+'</div></div>'+parts.map((part,i)=>{
    const t=state.tracks[i];
    return '<div class="row '+(t.mute?'muted':'')+'" style="--color:'+colors[i]+'">'+
      '<div class="track"><button id="mute'+i+'" title="'+(t.mute?'Unmute ':'Mute ')+part+'">'+glyph(t.mute?'mute':part)+'</button>'+
      '<div><strong>'+part+'</strong><label class="instrument">'+patches[i][t.patch]+glyph('down')+
      '<select aria-label="'+part+' sound" id="patch'+i+'">'+options(patches[i],t.patch)+'</select></label></div></div>'+
      '<button class="notes" id="roll'+i+'" title="Edit '+part+'"></button>'+
      '<div class="tools"><button id="lock'+i+'" class="'+(t.lock?'on':'')+'" title="'+(t.lock?'Unlock ':'Lock ')+part+'">'+glyph(t.lock?'lock':'open')+'</button>'+
      '<button id="new'+i+'" title="Regenerate '+part+'" '+(t.lock?'disabled':'')+'>'+glyph('refresh')+'</button></div></div>';
  }).join('')+'<div id="playline"><b id="line"></b></div>';
  state.degrees.forEach((_,b)=>$('ch'+b).onchange=e=>change(()=>state.degrees[b]=+e.target.value));
  state.tracks.forEach((t,i)=>{
    $('mute'+i).onclick=()=>change(()=>t.mute=!t.mute);
    $('lock'+i).onclick=()=>change(()=>{
      const {x,y,drift,style}=state;t.lock=t.lock?null:{x,y,drift,style,attacks:score.tracks[1].notes.map(n=>n.step)};
    });
    $('new'+i).onclick=()=>change(()=>reroll(i));
    $('patch'+i).onchange=e=>change(()=>t.patch=+e.target.value);
    $('roll'+i).onclick=()=>editor(i);
  });
}
function refresh(){
  score=compose(state);
  score.tracks.forEach(({notes},i)=>{
    const pitches=notes.map(n=>n.n);
    const lo=Math.min(...pitches),hi=Math.max(...pitches);
    $('roll'+i).innerHTML=notes.map(n=>{
      const y=i===3?[36,37,38,42,46].indexOf(n.n)/4:(hi===lo?.5:(n.n-lo)/(hi-lo));
      return '<b style="left:calc('+n.t*6.25+'% + 1px);width:calc('+n.d*6.25+'% - 1px);height:'+(i===0?5:6)+'px;bottom:'+(18+y*59)+'%;opacity:'+Math.min(1,n.v/99+.13)+'"></b>';
    }).join('');
    if(graph)graph.channels[i].gain.setTargetAtTime(state.tracks[i].mute?0:(state.tracks[i].level??100)/100,ctx.currentTime,.01);
  });
  if(graph) graph.room.gain.setTargetAtTime(state.space/140,ctx.currentTime,.02);
  tick(true);
}
function render(){
  $('name').textContent=state.name;
  $('save').classList.toggle('on',library.some(entry=>JSON.stringify(entry)===JSON.stringify(state)));
  $('count').textContent=library.length||'';
  $('undo').disabled=!past.length;$('redo').disabled=!future.length;
  setStyle(state.style);setKey(state.key+(state.major?12:0));
  $('tempo').value=state.bpm;
  $('drift').classList.toggle('on',state.drift);
  $('drift').setAttribute('aria-pressed',state.drift);
  for(const id of ['swing','space']){$(id).value=state[id];slider(id)}
  sequence();refresh();landscape($('art'),state.x,state.y);
  if(playing&&unit!==60/state.bpm)start(Math.round(current()*4)%64/4);
  store('session',state);
}
function modal(title,html,wide=false){
  $('modalTitle').textContent=title;
  $('content').innerHTML=html;
  $('modal').style.width=wide?'min(840px,96vw)':'';
  $('modal').showModal();
}
$('close').onclick=()=>$('modal').close();
$('modal').onclick=e=>{if(e.target===$('modal'))$('modal').close()};
$('name').onclick=()=>{
  modal('Rename idea','<input id="rename" maxlength="36" aria-label="Name"><button class="btn lime" id="apply">Rename</button>');
  $('rename').value=state.name;$('rename').select();
  $('rename').onkeydown=e=>{if(e.key==='Enter')$('apply').click()};
  $('apply').onclick=()=>{change(()=>state.name=$('rename').value.trim()||state.name);$('modal').close()};
};
$('save').onclick=()=>{
  if($('save').classList.contains('on'))return saved();
  const next=[clone(state),...library];
  if(store('library',next)){library=next;render();notify('Saved on this device')}
};
function saved(){
  modal('Saved ideas',library.length?'':'<p>Bookmark an idea to store a snapshot in this browser.</p>');
  library.forEach((entry,k)=>{
    const row=document.createElement('div');row.className='saved';
    row.innerHTML='<button class="btn"><span></span><small>'+styles[entry.style].name+' · '+entry.bpm+'</small></button><button title="Remove">'+glyph('close')+'</button>';
    row.querySelector('span').textContent=entry.name;
    row.firstChild.onclick=()=>{change(()=>state=clone(entry));jump(0);$('modal').close()};
    row.lastChild.onclick=()=>{
      const next=library.filter((_,idx)=>idx!==k);
      if(store('library',next)){library=next;render();saved()}
    };
    $('content').append(row);
  });
}
$('saves').onclick=saved;
$('studio').onclick=()=>window.scrollTo({top:0,behavior:'smooth'});
$('help').onclick=()=>modal('How to play',`
<p><strong>Press Space.</strong> Drag the white dot up for more movement or right for brighter timbres and higher voicings. Drift traces one orbit every four bars.</p>
<p><strong>Shape a phrase.</strong> Click any note lane to edit it or mix its volume. Draw melody follows your contour and snaps to the key. Choose a chord above a bar to reharmonize the generated parts.</p>
<p><strong>Keep the good bits.</strong> Click an instrument icon to mute. A lock protects that part from the pad, style patterns and regeneration. Key, chords and swing still apply to the ensemble. Locking the melody, voice or bass also holds the chord progression during generation.</p>
<p><strong>Collect takes.</strong> Click the title to rename. Bookmark snapshots in this browser and recall them from Saved. Export files before clearing browser storage.</p>`);
function editor(i,draw=false){
  modal(draw?'Draw melody':'Edit '+parts[i].toLowerCase(),
    '<p>'+(draw?'Drag to trace a line. Each new stroke starts a note. Leave space between strokes for rests.':'Tap a cell to toggle a note. Changes snap to the grid. Drag across cells to paint.')+'</p>'+
    '<label>Track volume <output id="levelValue"></output><input type="range" min="0" max="140" id="level"></label><canvas id="sketch"></canvas><div class="saved"><button class="btn" id="clear">Clear</button><button class="btn" id="reset">Original</button><button class="btn lime" id="apply">Apply</button></div>',true);
  const track=state.tracks[i];
  $('level').value=track.level??100;
  const preview=()=>{
    slider('level');
    if(graph)graph.channels[i].gain.setTargetAtTime(track.mute?0:$('level').value/100,ctx.currentTime,.01);
  };
  $('level').oninput=preview;preview();
  $('modal').onclose=()=>{
    $('modal').onclose=null;
    if(graph)graph.channels[i].gain.setTargetAtTime(track.mute?0:(track.level??100)/100,ctx.currentTime,.01);
  };
  const el=$('sketch'), original=score.tracks[i].notes;
  const scale=OT.SCALES[state.major?'major':'minor'].st;
  const low=[45,55,26,0,42][i];
  const pitches=i===3?[36,37,38,42,46]:Array.from({length:36},(_,k)=>low+k).filter(n=>scale.includes(OT.mod(n-state.key,12)));
  for(const note of original)if(!pitches.includes(note.n))pitches.push(note.n);
  pitches.sort((a,b)=>b-a);
  let grid,prev,erase;
  const group=()=>Array.from({length:64},(_,k)=>original.filter(n=>n.step===k).map(({n,len,v})=>({n,len,v})));
  const empty=()=>Array.from({length:64},()=>[]);
  function paint(){
    const {c,w,h}=surface(el), dx=(w-32)/64,dy=h/pitches.length;
    pitches.forEach((n,j)=>{
      c.fillStyle=j%2?'#ffffff06':'#ffffff0d';c.fillRect(32,j*dy,w-32,dy-1);
      c.fillStyle='#ccc';c.font='10px sans-serif';c.fillText(i===3?({36:'Kick',37:'Rim',38:'Snare',42:'Hat',46:'Open'})[n]:keys[n%12]+(Math.floor(n/12)-1),2,(j+.75)*dy);
    });
    grid.forEach((cell,k)=>{
      c.fillStyle=k%16===0?'#aaa':k%4===0?'#555':'#28282d';c.fillRect(32+k*dx,0,1,h);
      for(const note of cell){
        const next=grid.findIndex((g,a)=>a>k&&g.some(o=>i===1||i===2||i===4||o.n===note.n));
        const length=Math.min(next<0?64-k:next-k,note.len);
        c.fillStyle=colors[i];c.fillRect(33+k*dx,pitches.indexOf(note.n)*dy+1,dx*length-1,dy-2);
      }
    });
  }
  grid=draw?empty():group();paint();
  $('reset').onclick=()=>{grid=group();paint()};
  $('clear').onclick=()=>{grid=empty();paint()};
  gesture(el,()=>{prev=null},({x,y})=>{
    const col=clamp(Math.floor((x*el.clientWidth-32)/(el.clientWidth-32)*64),0,63);
    const row=Math.min(pitches.length-1,Math.floor((1-y)*pitches.length));
    if(!prev)erase=!draw&&grid[col].some(o=>o.n===pitches[row]);
    const distance=prev?Math.abs(col-prev.col):0;
    for(let j=distance?1:0;j<=distance;j++){
      const k=distance?prev.col+j*Math.sign(col-prev.col):col;
      const n=pitches[distance?Math.round(prev.row+(row-prev.row)*j/distance):row];
      if(i===1||i===2||i===4)grid[k]=[];
      else grid[k]=grid[k].filter(o=>o.n!==n);
      if(!erase)grid[k].push({n,len:1,v:93});
    }
    prev={col,row};paint();
  },()=>{});
  $('apply').onclick=()=>{
    if(draw) for(let k=63;k>0;k--){
      if(grid[k][0]&&grid[k][0].n===grid[k-1][0]?.n){
        grid[k-1][0].len+=grid[k][0].len;grid[k]=[];
      }
    }
    change(()=>{
      track.level=+$('level').value;
      const edits=track.edits;
      const before=group();
      grid.forEach((g,k)=>{if(draw||JSON.stringify(g)!==JSON.stringify(before[k]))edits[k]=g});
    });
    $('modal').close();
  };
}
$('draw').onclick=()=>editor(1,true);
$('tap').onclick=()=>{
  modal('Tap a bassline',`
    <p>Tap the pad or press Space. The first hit starts a bar. Tap the rest at ${state.bpm} BPM, or toggle steps below. The rhythm repeats under each chord.</p>
    <button id="hit">Tap here</button>
    <div id="steps"></div>
    <div class="saved"><button class="btn" id="clear">Clear</button><button class="btn" id="shift">Shift +1</button><button class="btn lime" id="apply">Apply</button></div>
    <p>Apply replaces the bass rhythm and its note edits. Regenerate the bass to return to generated rhythms.</p>`);
  const hits=new Set(state.tracks[2].taps);
  const stepTime=15000/state.bpm;
  let first=null;
  function show(){
    $('apply').disabled=!hits.size;
    $('steps').innerHTML=Array.from({length:16},(_,i)=>'<button aria-label="Step '+(i+1)+'" aria-pressed="'+hits.has(i)+'"></button>').join('');
    [...$('steps').children].forEach((el,i)=>el.onclick=()=>{
      if(hits.has(i))hits.delete(i);else hits.add(i);
      show();
    });
  }
  function tap(){
    const now=performance.now();
    if(first===null || now-first>16*stepTime){first=now;hits.clear()}
    const step=Math.min(15,Math.round((now-first)/stepTime));
    hits.add(step);show();
    $('hit').animate([{background:'#ffb76a',color:'#101012'},{}],{duration:190});
    ctx ||= new AudioContext();
    ctx.resume();
    const osc=ctx.createOscillator(),amp=ctx.createGain(),at=ctx.currentTime;
    osc.connect(amp);amp.connect(ctx.destination);
    osc.frequency.setValueAtTime(165,at);osc.frequency.exponentialRampToValueAtTime(74,at+.05);
    amp.gain.setValueAtTime(.32*$('volume').value/100,at);amp.gain.exponentialRampToValueAtTime(.0001,at+.18);
    osc.start(at);osc.stop(at+.19);
  }
  $('hit').onpointerdown=tap;
  $('hit').onclick=e=>{if(!e.detail)tap()};
  $('modal').onkeydown=e=>{if(e.key===' '){e.preventDefault();if(!e.repeat)tap()}};
  $('modal').onclose=()=>{$('modal').onkeydown=null;$('modal').onclose=null};
  $('clear').onclick=()=>{hits.clear();first=null;show()};
  $('shift').onclick=()=>{
    const moved=[...hits].map(h=>(h+1)%16);
    hits.clear();moved.forEach(h=>hits.add(h));show();
  };
  $('apply').onclick=()=>{
    change(()=>{
      const track=state.tracks[2];
      track.taps=[...hits].sort((a,b)=>a-b);
      track.edits={};track.mute=false;
    });
    $('modal').close();
    if(!playing)toggle();
  };
  show();
};
$('export').onclick=()=>{
  modal('Export to Ableton',`
    <p>Four bars at ${state.bpm} BPM. Unzip and drag the individual clips onto separate tracks in Live. Load instruments for MIDI and a GM-mapped Drum Rack for drums.</p>
    <button class="btn lime" id="pack">MIDI clips · ZIP</button>
    <button class="btn" id="multi">Multitrack MIDI</button>
    <button class="btn" id="mix">Stereo loop · WAV</button>
    <button class="btn" id="stems">Audio stems · ZIP</button>
    <p id="status">The stereo loop follows track mutes. Other exports include all five parts. Audio is 44.1 kHz, 16-bit stereo.</p>`);
  for(const id of ['pack','multi','mix','stems']) $(id).onclick=async()=>{
    const s=clone(state), {tracks}=compose(s);
    const base=s.name.replace(/[^\w -]/g,'').trim()+' '+s.bpm+'bpm '+keys[s.key]+(s.major?'maj':'min');
    const status=$('status');
    const buttons=$('content').querySelectorAll('button');
    buttons.forEach(b=>b.disabled=true);
    try{
      status.textContent='Preparing files…';
      let data,extension;
      if(id==='multi'){data=midi(s,tracks);extension='.mid'}
      else if(id==='mix'){data=await renderAudio(s,tracks);extension='.wav'}
      else{
        const files=[];
        for(const [i,t] of tracks.entries()){
          status.textContent='Preparing '+t.name+'…';
          const bytes=id==='pack'?midi(s,[t]):await renderAudio(s,tracks,i);
          files.push({name:base+' '+t.name+(id==='pack'?'.mid':'.wav'),bytes});
        }
        data=OT.zip(files);extension=id==='pack'?' MIDI.zip':' Stems.zip';
      }
      const a=document.createElement('a');
      a.href=URL.createObjectURL(new Blob([data]));a.download=base+extension;a.click();
      setTimeout(()=>URL.revokeObjectURL(a.href),30000);
      status.textContent='Download prepared.';
    }catch(error){status.textContent='Export failed. '+error.message}
    finally{buttons.forEach(b=>b.disabled=false)}
  };
};
window.addEventListener('keydown',e=>{
  if($('modal').open||/INPUT|SELECT/.test(e.target.tagName)||e.altKey)return;
  const key=e.key.toLowerCase();
  if(e.ctrlKey||e.metaKey){
    if(key==='z'){e.preventDefault();$(e.shiftKey?'redo':'undo').click()}
    return;
  }
  if(e.repeat)return;
  if(key===' '){e.preventDefault();toggle()}
  if(key==='n')generate();
  if(key==='s')$('save').click();
});
new ResizeObserver(()=>{landscape($('art'),state.x,state.y);tick(true)}).observe($('pad'));
render();slider('volume');transport();animate();

scenes.forEach(([name,style,key,bpm,,,,,,description],idx)=>{
  const button=document.createElement('button');
  const cover=['#a3ffbd','#ff824f','#c6b0ff','#73d8ff','#f2a4d5','#ffda86','#b8a4ff','#97efd7','#ffd096','#bcfa6d'][idx];
  let art='<svg viewBox="0 0 64 64" style="background:'+cover+'">';
  for(let k=0;k<23;k++){
    const a=idx*47+k*2;
    art+='<ellipse cx="32" cy="32" rx="'+(k+5)+'" ry="'+(k*1.5+13)+'" transform="rotate('+a+' 28 20)" fill="none" stroke="#18181c" stroke-width="1.3"/>';
  }
  button.innerHTML=art+'</svg><span>'+name+'<small>'+description+' · '+bpm+' BPM</small></span>';
  button.onclick=()=>{
    change(()=>state=scene(idx)); jump(0);
    if(!playing)toggle();
    window.scrollTo({top:0,behavior:'smooth'});
  };
  $('scenes').append(button);
});
