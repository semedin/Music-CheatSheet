// The edited four bars are the source phrase. Each section can end anywhere
// on a bar line. Accents and omissions are repeatable for export and recall.
const roles=['Enter','Groove','Thin','Build','Break','Drop','Release','Voice','Pulse','Open','Suspend'];
function cutaway(){
  return [['Thin',4],['Suspend',6],['Drop',8],['Groove',6],['Build',4],['Drop',4]];
}
function entrance(){
  return [['Voice',8],['Pulse',8],['Open',8],['Groove',4],['Drop',4]];
}
const forms=[
  [['Groove',6],['Thin',2],['Groove',6],['Break',3],['Build',3],['Drop',8],['Release',4]],
  [['Enter',4],['Groove',8],['Build',3],['Break',1],['Drop',6],['Thin',2],['Groove',8]],
  [['Groove',8],['Break',5],['Build',3],['Drop',8],['Thin',4],['Release',4]],
  [['Thin',4],['Groove',6],['Break',2],['Groove',8],['Build',4],['Drop',8]],
  [['Groove',4],['Build',6],['Drop',6],['Thin',4],['Build',3],['Break',1],['Drop',8]]
];
function arc(index,bars=32){
  if(bars===4)return [];
  if(bars===16)return (index%2?
    [['Groove',6],['Break',2],['Drop',6],['Release',2]]:
    [['Enter',2],['Groove',4],['Build',3],['Break',1],['Drop',6]]);
  const first=forms[index%forms.length];
  return (bars===64?first.concat(forms[(index+2)%forms.length]):first).map(row=>[...row]);
}
function beatsOf(s){
  return s.form?.length?s.form.reduce((total,[,bars])=>total+bars*4,0):16;
}
function arrange(s,phrase){
  const beats=beatsOf(s);
  const tracks=phrase.tracks.map(t=>({...t,notes:[]}));
  const markers=[];
  if(!s.form?.length)return {...phrase,beats,markers:phrase.chords.map((c,b)=>({t:b*4,text:c.name}))};
  const seed=s.take??0;
  let start=0;
  for(const [section,[role,bars]] of s.form.entries()){
    const len=bars*16;
    const next=s.form[(section+1)%s.form.length][0];
    const random=OT.rng(4319+seed*79+section*983);
    const gap=role==='Suspend'?1:next==='Drop'?[2,4,6,8][Math.floor(random()*4)]:next==='Break'?2:0;
    const previousRole=s.form[section-1]?.[0];
    const lateEntry=role==='Drop'&&previousRole!=='Suspend'&&random()<.38?4:0;
    const absent=random()<.5?0:4;
    const breath=Math.floor(random()*Math.max(1,bars-1))*16+12;
    const contour=random()*Math.PI*2;
    markers.push({t:start/4,text:role});
    for(let k=0;k<bars;k++){
      const bar=start/16+k, srcBar=bar%4;
      const push=Math.sin(bar*1.7+contour)*.009;
      for(const [i,source] of phrase.tracks.entries()){
        if(i>=RISE)continue;
        const lane=s.tracks[i];
        for(const n of source.notes){
          if(Math.floor(n.step/16)!==srcBar)continue;
          const h=n.step%16, local=k*16+h, step=start+local;
          const kick=i===KICK, hat=i===3&&n.n>=42;
          const p=local/len;
          const wave=Math.sin(p*Math.PI*2+contour);
          let intensity=.82+.08*wave;
          if(local>=len-gap)continue;
          // Hold a little space around the return, then reveal one part at a time.
          if(role==='Suspend'){
            // Hold the bass out through the entire lift. The riff and air stay present.
            if(i===2||kick||i===3&&p<.37&&!hat)continue;
            intensity=.66+.51*p;
          }else if(role==='Voice'){
            if(i!==4 && !(kick&&k===bars-1) && !(hat&&local>=len-6))continue;
            intensity=i===4?.76+.16*wave:.68;
          }else if(role==='Pulse'){
            if(i<2||i===3&&!kick&&!(hat&&h%4===2&&k>=bars-2))continue;
            intensity=i===4?.93:.67+.12*p;
          }else if(role==='Open'){
            if(i===0||i===1&&p<.52||hat&&h%2&&p<.45)continue;
            intensity=.66+.29*p;
          }else if(role==='Enter'){
            if(i===2&&p<.47||i===1&&p<.7||hat&&h%2)continue;
            intensity=.46+.47*p;
          }else if(role==='Thin'){
            if(i===absent||i===1&&k%2===0||hat&&h%2||i===3&&!kick&&!hat)continue;
            intensity=.54+.12*wave;
          }else if(role==='Break'){
            if(kick||i===2||i===3&&(!hat||h%4!==2)||i===1&&p>.7)continue;
            intensity=.45+.21*Math.sin(p*Math.PI);
          }else if(role==='Build'){
            if(i===2&&p>.74||kick&&p>.89||i===0&&p>.83)continue;
            intensity=.42+.72*p;
          }else if(role==='Drop'){
            if(local<lateEntry&&i!==1||local<16&&(i===0||i===4)||hat&&local<8)continue;
            intensity=1.09-.13*p;
          }else if(role==='Release'){
            if(i===1&&p>.47||i===2&&p>.75||i===3&&p>.87)continue;
            intensity=.86-.51*p;
          }else if(i===absent&&p<.35||i===1&&k===1||i===3&&!kick&&local>=breath&&local<breath+4)continue;
          // Shape the top end independently from the pulse.
          if(hat && h%2 && (role==='Groove'&&p<.49||role==='Release'&&p>.28))continue;
          if(i===3 && n.n===37 && role==='Groove'&&p<.24)continue;
          const canVary=!lane.lock&&!Object.keys(lane.edits).length&&!lane.taps;
          if(canVary && (i===1||hat) && random()<.14*(1.15-intensity))continue;
          const timeShift=kick||i===2||n.clip?0:push+(random()-.5)*.009;
          const time=Math.max(start/4,n.t+4*(bar-srcBar)+timeShift);
          const level=kick?.94+.065*intensity:i===2?.77+.24*intensity:.44+.62*intensity;
          const top=hat?(role==='Build'?.38+p*.96:role==='Groove'?.62+.5*p:role==='Drop'?1.21:1):1;
          const v=Math.max(1,Math.min(127,Math.round(n.v*top*level*(kick?1:.95+random()*.09))));
          const tone=Math.max(.04,Math.min(.97,n.tone+.77*(intensity-.8)+.065*wave));
          const lift=canVary&&i===1&&role==='Build'&&p>.65&&n.n<70&&h%3===0;
          tracks[i].notes.push({...n,n:n.n+(lift?12:0),step,t:time,v,tone,
            d:Math.min(n.d,(start+len-gap)/4-time)});
        }
      }
    }
    // A crescendo of muted ghost strokes narrows into a silence. Keep
    // manually programmed and locked drum parts intact.
    if((role==='Build'||role==='Suspend')&&!s.tracks[3].lock&&!Object.keys(s.tracks[3].edits).length){
      const drums=tracks[3].notes;
      for(let j=Math.max(0,len-24);j<len-gap;j++){
        const step=start+j;
        if(j<len-12 && j%2 || drums.some(n=>n.step===step&&n.n===38))continue;
        drums.push({n:38,step,t:offset(step,s.swing),d:.09,v:Math.round(30+64*(1-(len-j)/24)),tone:j/len});
      }
    }
    // Anchor the lift to the last beat and the fall to the first. Keep
    // ornaments independent of the groove RNG and avoid crowding the hook.
    for(const i of [RISE,FALL,CANDY]){
      if(!fxEnabled(s,i,section))continue;
      const lane=s.tracks[i];
      const rng=OT.rng(251+lane.seed*737+section*47);
      const automatic=i===CANDY&&!Object.keys(lane.edits).length;
      const sparse=new Set();
      if(automatic){
        for(let bar=0;bar<bars;bar+=4){
          const candidates=Array.from({length:Math.min(4,bars-bar)},(_,j)=>bar+j);
          const weight=k=>{
            const count=tracks[1].notes.filter(n=>n.step>=start+k*16&&n.step<start+k*16+16).length;
            return count*.1+rng()+(k===0&&role==='Drop'?1:0);
          };
          const choice=candidates.map(k=>[k,weight(k)]).sort((a,b)=>a[1]-b[1])[0][0];
          sparse.add(choice);
        }
      }
      const anchor=i===RISE?start+len-64:start;
      const end=i===CANDY?start+len:anchor+64;
      for(let pos=anchor;pos<end;pos+=64){
        for(const n of phrase.tracks[i].notes){
          const step=n.step+pos;
          if(step<start||step>=start+len||automatic&&!sparse.has(Math.floor((step-start)/16)))continue;
          const t=step/4, d=Math.min(n.d,(start+len)/4-t-.002);
          const v=automatic?Math.round(n.v*(.8+.32*rng())):n.v;
          tracks[i].notes.push({...n,step,t,d,v});
        }
      }
    }
    start+=len;
  }
  for(const [i,{notes}] of tracks.entries()){
    notes.sort((a,b)=>a.t-b.t||a.n-b.n);
    const previous=new Map();
    for(const n of notes){
      const id=i===0||i===3?n.n:0;
      const prev=previous.get(id);
      if(prev)prev.d=Math.min(prev.d,n.t-prev.t-.002);
      previous.set(id,n);
    }
  }
  return {tracks,beats,markers};
}

// Suggestions start from the same source, preserving the user's key, tempo,
// chords, drawn notes, uploaded phrase and locks. Swap selected performers only.
function suggest(base,variant,seed){
  const copy=structuredClone(base);
  const hiphop=[2,4,8].includes(base.style);
  const recipes=[
    ['Slow reveal','Vocal texture, then kick, then open hats',15,[3,4],entrance()],
    ['Low-end switch','Syncopated bass after a six-bar suspension',16,[1,2,3],cutaway()],
    ['Tunnel','Held sub, shifting accents and an early break',10,[1,2,3],arc(0)],
    ['Offbeat weight','Driven sub and a tight four-on-the-floor kit',11,[2,3],arc(1)],
    ['Dub space','Delayed chords and a lower, filtered lead',13,[0,1],arc(3)],
    ['Broken pocket','Hip-hop drums and bass with space for a hook',5,[2,3],arc(2)]
  ];
  const order=hiphop?[5,4,0,2,1,3]:[0,1,2,3,4,5];
  const [name,description,id,lanes,form]=recipes[order[variant%order.length]];
  const donor=scene(id);
  const changed=[];
  for(const i of lanes.includes(3)?[...lanes,KICK]:lanes){
    const t=copy.tracks[i];
    if(t.lock||t.taps||Object.keys(t.edits).length||i===4&&copy.vocal)continue;
    Object.assign(t,{patch:donor.tracks[i].patch,style:donor.style,dark:!!donor.tracks[i].dark,
      seed:donor.tracks[i].seed+seed,mute:false});
    changed.push(parts[i]);
  }
  resetPlacements(copy);
  copy.form=form;
  copy.take=seed;
  if(changed.includes('Bass')){
    copy.drive=donor.drive??60;copy.pump=donor.pump??80;
  }
  copy.name=base.name.split(' / ')[0]+' / '+name;
  return {name,description,changed,state:copy};
}

function resetPlacements(s){
  for(const lane of s.tracks.slice(RISE))delete lane.placements;
}
function fxEnabled(s,i,j){
  return s.tracks[i].placements?.[j]??autoPlacement(s,i,j);
}
function autoPlacement(s,i,j){
  const role=s.form[j][0], next=s.form[(j+1)%s.form.length][0];
  if(i===RISE)return role==='Build'||['Drop','Open','Pulse'].includes(next)||role==='Break'&&next==='Groove';
  if(i===FALL)return ['Drop','Break','Release','Open'].includes(role);
  return role!=='Voice'&&role!=='Build';
}

// Semitone trajectories shared by the synth and MIDI pitch wheel.
function fxBend(i,patch,x){
  if(i===RISE)return [12*x*x,.3*x,7*x,12*(1-(1-x)**3),9*x+2*Math.sin(x*12),12*x**4][patch];
  return -[12*x**.6,7*x,.25*x,5*x,12*(1-(1-x)**4),10*x*x][patch];
}
function withBends(s,track){
  const i=track.ch;
  if(i!==RISE&&i!==FALL)return track;
  const cc=[[101,0],[100,0],[6,12],[38,0],[101,127],[100,127]].map(([cc,v])=>({t:0,cc,v}));
  const pb=[];
  for(const {t,d} of track.notes){
    const steps=Math.ceil(d*32);
    for(let k=0;k<steps;k++){
      pb.push({t:t+d*k/steps,v:8191*fxBend(i,s.tracks[i].patch,k/steps)/12});
    }
    pb.push({t:t+d,v:0});
  }
  return {...track,cc,pb};
}
