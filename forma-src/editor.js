// Work on a private phrase. Only Apply writes to the project and its undo stack.
function editor(i,draw=false){
  const track=state.tracks[i], original=score.tracks[i].notes;
  const drum=i===3||i===KICK, poly=i===0||i===3;
  const running=playing;
  if(running)toggle();
  modal(parts[i]+' · Piano roll',`
    <div class="rollBar">
      <button class="btn" id="listen"></button>
      <select id="monitor" aria-label="Preview mode"><option>Solo</option><option>With band</option></select>
      <select id="instrument" aria-label="Sound">${options(patches[i],track.patch)}</select>
      <button class="btn" id="strike">Audition</button>
      <label class="audible"><input type="checkbox" id="enabled" ${track.mute?'':'checked'}> In mix</label>
      ${i===KICK?'<button class="btn" id="oneKick">Kick WAV</button><button class="btn" id="allKicks">16 kicks · ZIP</button>':''}
    </div>
    ${i>=RISE&&state.form?.length?'<div id="placements" class="rollBar"></div>':''}
    <div class="rollBar">
      <div class="rollGroup" id="modes">
        <button id="pencil">Draw</button>${i===1?'<button id="trace">Trace</button>':''}
        <button id="erase">Erase</button><button id="pan">Pan</button>
      </div>
      <div class="rollGroup"><button id="back" title="Undo edit">${glyph('undo')}</button><button id="forward" title="Redo edit">${glyph('redo')}</button></div>
      <div class="rollGroup"><button id="xLess" aria-label="Zoom out horizontally">−</button><span id="zoom"></span><button id="xMore" aria-label="Zoom in horizontally">+</button></div>
      ${i===KICK?'':'<div class="rollGroup"><button id="yLess" aria-label="Shorter rows">−</button><span>Rows</span><button id="yMore" aria-label="Taller rows">+</button></div>'}
      <button class="btn" id="fit">Fit</button>
      <div class="rollGroup" id="barLinks">${[1,2,3,4].map(b=>'<button title="Zoom to bar '+b+'">'+b+'</button>').join('')}</div>
    </div>
    <div id="rollScroll">
      <div id="rollTime"></div>
      <div id="rollBody"><div id="rollKeys"></div><div id="rollGrid"><div id="blocks"></div><div id="needle" hidden></div></div></div>
    </div>
    <div class="rollBar" id="rollMix">
      <strong id="pitch"></strong>
      <label>Velocity <output id="velocityValue"></output><input type="range" id="velocity" min="1" max="127"></label>
      <label>Volume <output id="levelValue"></output><input type="range" id="level" min="0" max="140" value="${track.level??100}"></label>
      <button id="removeNote" class="btn">Delete note</button>
    </div>
    <div class="rollBar">
      <p id="guide"></p>
      <button id="clear" class="btn">Clear</button><button id="reset" class="btn">Original</button><button id="apply" class="btn lime">Apply</button>
    </div>`);
  const dialog=$('modal'), scroll=$('rollScroll'), grid=$('rollGrid');
  dialog.classList.add('piano');
  dialog.style.setProperty('--ink',colors[i]);
  const scale=OT.SCALES[state.major?'major':'minor'].st;
  const average=original.length?original.reduce((sum,n)=>sum+n.n,0)/original.length:[60,60,35,0,54,0,52,52,66][i];
  const low=clamp(Math.round(average)-21,16,85);
  const pitches=i===KICK?[36]:i===3?[46,42,38,37]:
    Array.from({length:43},(_,j)=>low+j).filter(n=>scale.includes(OT.mod(n-state.key,12)));
  for(const {n} of original)if(!pitches.includes(n))pitches.push(n);
  pitches.sort((a,b)=>b-a);
  const label=n=>drum?({36:'Kick',37:'Rim',38:'Snare',42:'Hat',46:'Open'})[n]:keys[n%12]+(Math.floor(n/12)-1);
  const initialNotes=original.map(({step,n,len,v})=>({step,n,len,v}));
  let notes=draw?[]:clone(initialNotes), selected=null, mode, action, velocity=96;
  let placements=clone(track.placements??{});
  const undo=[],redo=[];
  const snap=()=>clone({notes,placements});
  function saveEdit(snapshot=snap()){
    undo.push(snapshot);if(undo.length>80)undo.shift();
    redo.length=0;
  }
  function restore(from,to){
    if(!from.length)return;
    to.push(snap());
    ({notes,placements}=from.pop());selected=null;paint();sections();
  }
  $('back').onclick=()=>restore(undo,redo);
  $('forward').onclick=()=>restore(redo,undo);
  $('clear').onclick=()=>{saveEdit();notes=[];selected=null;paint()};
  $('reset').onclick=()=>{saveEdit();notes=clone(initialNotes);placements=clone(track.placements??{});selected=null;paint();sections()};
  function sections(){
    const el=$('placements');
    if(!el)return;
    el.textContent=i===RISE?'End of':i===FALL?'Start of':'Play in';
    let bar=1;
    state.form.forEach(([role,size],j)=>{
      const b=document.createElement('button');
      const active=placements[j]??autoPlacement(state,i,j);
      b.textContent=bar+' · '+role;bar+=size;
      b.setAttribute('aria-pressed',active);
      b.onclick=()=>{saveEdit();placements[j]=!active;sections();paint()};
      el.append(b);
    });
    const auto=document.createElement('button');
    auto.textContent='Auto';
    auto.onclick=()=>{saveEdit();placements={};sections();paint()};
    el.append(auto);
  }
  const patch=()=>+$('instrument').value;
  if(i===KICK)kickButtons(patch);
  const noteAt=row=>({n:pitches[row],step:0,len:i===RISE?12:i===FALL?8:2,v:velocity});
  function draft(){
    const copy=clone(state), lane=copy.tracks[i];
    lane.patch=patch();lane.level=+$('level').value;lane.mute=!$('enabled').checked;
    if(i>=RISE)lane.placements=clone(placements);
    const group=(list,k)=>list.filter(n=>n.step===k).map(({n,len,v})=>({n,len,v})).sort((a,b)=>a.n-b.n);
    for(let k=0;k<64;k++){
      const after=group(notes,k);
      if(draw||JSON.stringify(after)!==JSON.stringify(group(initialNotes,k)))lane.edits[k]=after;
    }
    return copy;
  }
  $('apply').onclick=()=>{
    const result=draft();
    change(()=>state=result);
    dialog.close();
  };

  // Preview always plays the edited lane, including when it is muted in the mix.
  let preview,clock,originTime,queue,ptr,looping=false;
  const duration=60/state.bpm;
  function audio(){
    ctx ||= new AudioContext();
    if(ctx.state==='suspended')ctx.resume();
    preview ||= bus(ctx,state,$('volume').value/100);
    preview.channels[i].gain.value=+$('level').value/100;
    return preview;
  }
  function quiet(){
    clearInterval(clock);
    if(preview){
      const old=preview;
      old.out.gain.setTargetAtTime(0,ctx.currentTime,.008);
      setTimeout(()=>old.out.disconnect(),80);
      preview=null;
    }
  }
  function hear(note){
    const rack=audio();
    rack.hit(i,{...note,tone:state.x},ctx.currentTime+.008,Math.min(3,note.len*duration/4),patch());
  }
  $('strike').onclick=()=>hear(selected??notes[0]??noteAt(Math.floor(pitches.length/2)));
  $('instrument').onchange=()=>{if(!looping)quiet();$('strike').click()};
  function rebuild(){
    queue=Array.from({length:64},()=>[]);
    compose(draft()).tracks.forEach((lane,k)=>{
      if(k!==i&&(!$('monitor').selectedIndex||state.tracks[k].mute))return;
      for(const n of lane.notes)queue[n.step].push({n,k});
    });
  }
  $('monitor').onchange=rebuild;
  function pulse(){
    const now=ctx.currentTime;
    while(originTime+ptr*duration/4<now+.1){
      for(const {n,k} of queue[ptr%64]){
        const at=originTime+(Math.floor(ptr/64)*16+n.t)*duration;
        if(at<now-.06)continue;
        if(k===KICK)preview.duck(at,state.pump??80);
        preview.hit(k,n,Math.max(now,at),n.d*duration,k===i?patch():state.tracks[k].patch);
      }
      ptr++;
    }
    $('needle').style.left=(Math.max(0,now-originTime)/duration%16*6.25)+'%';
  }
  function listen(on,cue=0){
    quiet();looping=on;
    $('listen').innerHTML=on?glyph('stop')+'Stop':glyph('play')+'Loop';
    $('needle').hidden=!on;
    if(!on)return;
    audio();rebuild();ptr=cue*4;
    originTime=ctx.currentTime+.035-cue*duration;
    pulse();clock=setInterval(pulse,24);
  }
  $('listen').onclick=()=>listen(!looping,i===RISE&&notes.length?Math.floor(Math.min(...notes.map(n=>n.step))/4):0);
  $('level').oninput=()=>{
    slider('level');
    if(preview)preview.channels[i].gain.value=+$('level').value/100;
  };
  $('level').oninput();
  function tools(id){
    mode=id;
    for(const button of $('modes').children)button.setAttribute('aria-pressed',button.id===id);
    grid.dataset.mode=id;
    $('guide').textContent={
      pencil:'Drag to draw or move. Pull a note’s right edge to resize. Right-click deletes.',
      trace:'Drag a melodic contour. Leave gaps between strokes for rests.',
      erase:'Drag across notes to remove them.',
      pan:'Drag to scroll. Tap a bar number to zoom into it.'
    }[id];
  }
  for(const button of $('modes').children)button.onclick=()=>tools(button.id);
  tools(draw?'trace':'pencil');
  function length(note){
    let end=note.step+note.len;
    for(const other of notes)if(other.step>note.step&&(!poly||other.n===note.n))end=Math.min(end,other.step);
    return end-note.step;
  }
  function paint(){
    $('blocks').innerHTML=notes.map((n,k)=>{
      const width=length(n)*dx, top=pitches.indexOf(n.n)*dy;
      return '<div class="block'+(n===selected?' selected':'')+'" data-index="'+k+'" style="left:'+(n.step*dx+1)+'px;top:'+(top+2)+'px;width:'+(width-2)+'px;opacity:'+(.49+n.v/249)+'" title="'+label(n.n)+' · '+n.v+'">'+(width>40?label(n.n):'')+'<b></b></div>';
    }).join('');
    $('pitch').textContent=selected?label(selected.n)+' · '+length(selected)+'/16':'New note';
    $('velocity').value=selected?.v??velocity;slider('velocity');
    $('velocityValue').textContent=$('velocity').value;
    $('removeNote').disabled=!selected;
    $('back').disabled=!undo.length;$('forward').disabled=!redo.length;
    if(looping&&!action)rebuild();
  }
  let changing=false;
  $('velocity').oninput=e=>{
    velocity=+e.target.value;
    if(selected){
      if(!changing)saveEdit();
      changing=true;selected.v=velocity;
    }
    paint();
  };
  $('velocity').onchange=()=>{changing=false;if(selected)hear(selected)};
  function remove(){
    if(!selected)return;
    saveEdit();notes=notes.filter(n=>n!==selected);selected=null;paint();
  }
  $('removeNote').onclick=remove;
  let dx=18,dy=i===KICK?78:i===3?54:26;
  const keyWidth=56;
  function layout(x,y,focus){
    const midX=(scroll.scrollLeft+(scroll.clientWidth-keyWidth)/2)/dx;
    const midY=(scroll.scrollTop+(scroll.clientHeight-30)/2)/dy;
    const min=(scroll.clientWidth-keyWidth)/64;
    dx=clamp(x,min,105);dy=clamp(y,14,80);
    scroll.style.setProperty('--dx',dx+'px');
    scroll.style.setProperty('--dy',dy+'px');
    $('zoom').textContent=Math.round(dx*64/(scroll.clientWidth-keyWidth)*100)+'%';
    $('rollTime').innerHTML='<span>1/16</span>'+Array.from({length:16},(_,b)=>'<button data-cue="'+b+'">'+(b%4===0?b/4+1:dx>10?'· '+(b%4+1):'')+'</button>').join('');
    $('rollKeys').innerHTML=pitches.map(n=>'<button class="'+(n%12===state.key?'tonic':'')+'">'+label(n)+'</button>').join('');
    [...$('rollKeys').children].forEach((el,k)=>el.onclick=()=>hear(noteAt(k)));
    scroll.scrollLeft=(focus?.x??midX)*dx-(scroll.clientWidth-keyWidth)/2;
    scroll.scrollTop=(focus?.y??midY)*dy-(scroll.clientHeight-30)/2;
    $('xLess').disabled=dx<=min+.01;$('xMore').disabled=dx>=105;
    paint();
  }
  function center(){
    const rows=notes.map(n=>pitches.indexOf(n.n));
    return rows.length?(Math.max(...rows)+Math.min(...rows)+1)/2:pitches.length/2;
  }
  const fit=()=>layout(0,drum?dy:(scroll.clientHeight-30)/pitches.length,{x:32,y:center()});
  $('fit').onclick=fit;
  $('xMore').onclick=()=>layout(dx*1.5,dy);
  $('xLess').onclick=()=>layout(dx/1.5,dy);
  if(i!==KICK){
    $('yMore').onclick=()=>layout(dx,dy+6);
    $('yLess').onclick=()=>layout(dx,dy-6);
  }
  [...$('barLinks').children].forEach((el,k)=>el.onclick=()=>layout((scroll.clientWidth-keyWidth)/16,dy,{x:k*16+8}));
  $('rollTime').onclick=e=>{
    if(!e.target.dataset.cue)return;
    listen(true,+e.target.dataset.cue);
  };
  const cell=e=>{
    const rect=grid.getBoundingClientRect();
    return {col:clamp(Math.floor((e.clientX-rect.left)/dx),0,63),
      row:clamp(Math.floor((e.clientY-rect.top)/dy),0,pitches.length-1)};
  };
  function insert(note){
    notes=notes.filter(n=>n!==note&&(n.step!==note.step||poly&&n.n!==note.n));
    notes.push(note);selected=note;
  }
  function drag(e){
    if(!action||action.pointer!==e.pointerId)return;
    const {start,kind,old,prior}=action;
    const {col,row}=cell(e);
    if(kind==='pan'){
      scroll.scrollLeft=action.x-e.clientX;scroll.scrollTop=action.y-e.clientY;
      return;
    }
    if(kind==='erase'){
      notes=notes.filter(n=>n.n!==pitches[row]||col<n.step||col>=n.step+length(n));
      selected=null;
    }else if(kind==='trace'){
      const delta=col-prior.col;
      for(let j=0;j<=Math.abs(delta);j++){
        const r=delta?Math.round(prior.row+(row-prior.row)*j/Math.abs(delta)):row;
        insert({step:prior.col+j*Math.sign(delta),n:pitches[r],len:1,v:velocity});
      }
      action.prior={col,row};
    }else if(kind==='move'){
      selected.step=clamp(old.step+col-start.col,0,64-old.len);
      selected.n=pitches[row];
    }else if(kind==='resize'){
      selected.len=Math.max(1,col-selected.step+1);
    }else{
      selected.step=Math.min(col,start.col);
      selected.len=Math.abs(col-start.col)+1;
      selected.n=pitches[row];
    }
    paint();
  }
  grid.oncontextmenu=e=>e.preventDefault();
  grid.onpointerdown=e=>{
    if(action||e.button===1)return;
    e.preventDefault();grid.setPointerCapture(e.pointerId);
    const start=cell(e), hit=notes[e.target.closest('.block')?.dataset.index];
    const kind=e.button===2?'erase':mode!=='pencil'?mode:hit?e.target.tagName==='B'?'resize':'move':'new';
    action={pointer:e.pointerId,kind,start,prior:start,old:hit&&{...hit},x:e.clientX+scroll.scrollLeft,y:e.clientY+scroll.scrollTop};
    if(kind==='pan')return;
    action.snapshot=snap();
    if(kind==='new')insert({step:start.col,n:pitches[start.row],len:1,v:velocity});
    else if(kind==='move'||kind==='resize')selected=hit;
    else drag(e);
    if(selected&&!looping)hear(selected);
    paint();
  };
  grid.onpointermove=drag;
  grid.onlostpointercapture=e=>{
    if(!action||action.pointer!==e.pointerId)return;
    const {kind,old,snapshot}=action;
    action=null;
    if(kind==='pan')return;
    if(kind==='move'&&selected){
      notes=notes.filter(n=>n===selected||n.step!==selected.step||poly&&n.n!==selected.n);
      if(old.n!==selected.n&&!looping)hear(selected);
    }
    if(kind==='trace'){
      notes.sort((a,b)=>a.step-b.step);
      for(let j=notes.length-1;j>0;j--){
        const a=notes[j-1],b=notes[j];
        if(a.n===b.n&&a.step+a.len===b.step&&a.v===b.v){
          a.len+=b.len;notes.splice(j,1);if(selected===b)selected=a;
        }
      }
    }
    if(JSON.stringify(snapshot.notes)!==JSON.stringify(notes)){
      saveEdit(snapshot);
    }
    paint();
  };
  dialog.onkeydown=e=>{
    if(e.target.tagName==='SELECT')return;
    if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='z'){
      e.preventDefault();$(e.shiftKey?'forward':'back').click();
    }else if(e.key==='Delete'||e.key==='Backspace'){e.preventDefault();remove()}
    else if(e.key===' '&&e.target.tagName!=='BUTTON'){e.preventDefault();listen(!looping)}
  };
  const resize=()=>layout(dx,dy);
  window.addEventListener('resize',resize);
  dialog.onclose=()=>{
    quiet();window.removeEventListener('resize',resize);
    dialog.classList.remove('piano');dialog.onkeydown=dialog.onclose=null;
    if(running)start(beat);
  };
  sections();listen(false);
  const x=notes.length?Math.min(...notes.map(n=>n.step)):0;
  layout(Math.max(16,(scroll.clientWidth-keyWidth)/64),dy,{x:x<12?0:x+4,y:center()});
}
