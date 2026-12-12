// Four bars. Patterns are sixteenth-note positions in hexadecimal.
// Notes carry both a grid address for editing and performed timing for audio and MIDI.
const parts = ['Chords', 'Melody', 'Bass', 'Drums', 'Voice'];
const patches = [
  ['Velvet keys','Analog pad','Dub stab','Soft organ','Halo pad'],
  ['Glass pluck','Silk lead','FM bell','Marimba','Prism saw'],
  ['Round sub','Rubber bass','Deep 808','Reese','Pressure','Rumble','Knock'],
  ['Studio 909','Dusty kit','Warehouse','Trap kit','Piston'],
  ['Air choir','Vowel cut','Whisper','Low chant']
];
const styles = [
  // name, tempo, swing, sounds, kicks, backbeats, hats, bass, chord rhythm, hook
  ['Deep House',122,55,'0000','048c','4c','26ae','267ae','06c','0369ce'],
  ['UK Garage',132,61,'2110','07a','4c','236aef','0369bf','039','136abf'],
  ['Hip Hop',92,59,'0201','069','4c','02468ace','069d','0a','0357ac'],
  ['Melodic Techno',121,51,'4442','048c','4c','26ae','2367abef','08','03679ce'],
  ['Trap',144,53,'1223','06b','8','02468ace','06be','0','0378bd'],
  ['Afro House',118,56,'0300','048c','3b','269e','369ce','039','0368be'],
  ['Drum & Bass',172,51,'2132','0a','4c','02468ace','036ac','06','0236ac'],
  ['Peak Techno',138,50,'2444','048c','4c','26ae','26ae','06c','039e'],
  ['Lo-fi Hip Hop',80,62,'0201','079','4c','0268ae','079e','09','0369be'],
  ['Hypnotic Techno',142,52,'4252','048c','4c','13579bdf','159d','0','36bd']
].map(([name,bpm,swing,sounds,kick,snare,hat,bass,chord,hook]) =>
  ({name,bpm,swing,sounds:[...sounds].map(Number).concat(bpm>=130?1:0),kick,snare,hat,bass,chord,hook}));
const progressions = [
  [0,5,2,6],[0,3,5,4],[5,6,0,2],[0,0,5,6],[3,4,0,0],[0,2,3,5],
  [5,3,0,4],[0,6,5,3],[3,0,2,6],[0,5,3,6],[0,4,3,4],[5,2,6,0]
];
const shapes = [[2,4,3,2,0,1],[0,2,4,3,2,0],[4,2,0,2,1,-1],[2,2,3,4,2,1],
  [0,4,2,0,-1,0],[4,5,4,2,0,2],[2,0,1,2,4,3],[0,-1,0,2,3,2]];
const keys = OT.SHARP;
// Different starting points for the instrument. No samples or transcribed melodies.
const scenes=[
  ['Night Signal',3,8,121,3,'4442',.59,.62,39,'Rolling arpeggio'],
  ['Pressure Drop',7,5,138,3,'2444',.43,.55,17,'Driven sub'],
  ['Pale Horizon',3,4,126,2,'4410',.73,.46,61,'Wide lead'],
  ['Low Orbit',3,8,121,4,'4012',.26,.19,47,'Sparse pulse'],
  ['Velvet Circuit',0,5,122,0,'0000',.59,.62,32,'Deep house'],
  ['Tape Delay',2,9,92,5,'0201',.34,.4,26,'Hip hop'],
  ['Ghost Choir',7,4,134,3,'20441',.58,.44,52,'Vocal response'],
  ['Undertow',9,9,142,3,'42523',.39,.58,48,'Rumble & chant'],
  ['Loose Change',1,2,132,9,'21101',.48,.61,33,'UK garage'],
  ['Knock Code',7,2,132,3,'24640',.58,.5,20,'Tuned offbeats']
];
function scene(index){
  const [name,style,key,bpm,prog,sounds,x,y,space]=scenes[index];
  const rhythmOnly=['Pressure Drop','Knock Code','Undertow'].includes(name);
  const vocal=['Night Signal','Ghost Choir','Undertow'].includes(name);
  const tracks=parts.map((part,i)=>{
    const mute=(rhythmOnly && i<2) || (name==='Ghost Choir' && part==='Melody') ||
      (part==='Voice' && !vocal);
    const taps=name==='Knock Code' && part==='Bass' ? [2,6,9,10,14] : null;
    return {patch:Number(sounds[i]??0),seed:i*9+index*11,taps,mute,lock:null,edits:{}};
  });
  return {name,style,key,bpm,major:name==='Knock Code',swing:styles[style].swing,
    space,x,y,drift:false,degrees:[...progressions[prog]],tracks};
}
const initial = () => scene(0);

function harmony(s) {
  const scale = s.major ? 'major' : 'minor';
  const intervals = OT.SCALES[scale].st;
  const qualities = s.major ? ['maj7','m7','m7','maj7','7','m7','m7b5'] :
    ['m7','m7b5','maj7','m7','m7','maj7','7'];
  return intervals.map((offset,i)=>{
    const root=(s.key+offset)%12, q=qualities[i];
    return {root,iv:OT.Q[q].iv,name:OT.chordName(root,q,s.key,scale)};
  });
}
function position(s,step) {
  const phase=step*Math.PI/32;
  const orbit=(v,delta)=>v+(s.drift?Math.min(.24,v,1-v)*delta:0);
  return {x:orbit(s.x,Math.cos(phase)),y:orbit(s.y,Math.sin(phase))};
}
const steps = p => [...p].map(h=>parseInt(h,16));
const offset = (step,swing) => (step + (step%2 ? (swing-50)/50 : 0))/4;
function compose(s) {
  const bank=harmony(s), chords=s.degrees.map(d=>bank[d]);
  const occupied=new Set();
  const tracks=s.tracks.map((track,i)=>{
    const {seed,edits}=track, pad=track.lock || s, g=styles[pad.style];
    const notes=[];
    let prev;
    for(let b=0;b<4;b++){
      const {iv,root}=chords[b], base=b*16;
      const {x,y}=position(pad,base+8);
      const put=(step,n,len,v)=>{
        const start=base+step;
        notes.push({step:start,n,len:Math.min(16-step,len),v,tone:position(pad,start).x});
      };
      // Keep the anchors, move or omit the pickups. Repeat the question in bar 3.
      const phrase=(pattern,extras)=>{
        const hits=steps(pattern);
        const rng=OT.rng(1+seed*79+b%2);
        const selected=hits.filter((_,k)=>!k || rng()<.42+y*.9);
        if(seed%3===1 && selected.length>1) selected[1]=Math.min(15,selected[1]+1);
        if(seed%3===2 && selected.length>1) selected[1]--;
        if(y>.7 || b===3) selected.push(steps(extras)[(seed+b)%extras.length]);
        if(y>.88) selected.push(steps(extras)[(seed+2)%extras.length]);
        return [...new Set(selected)].sort((a,b)=>a-b);
      };
      const hypnotic=pad.style===9;
      const techno=pad.style===3||pad.style===7||hypnotic;
      if(i===0){
        const voicing=OT.voice(root,iv,58+Math.round(x*7)+seed%4-2,prev);
        prev=voicing;
        const hits=techno && y<.7 ? (seed%3===0?[0]:seed%3===1?[0,10]:[0,6,12]) : phrase(g.chord,'27be');
        hits.forEach((h,k)=>{
          const len=techno && hits.length===1 ? 15 : Math.min((hits[k+1]??16)-h, Math.max(2,Math.round(13-y*11)-k));
          voicing.forEach((n,j)=>put(h,n,len,82-8*(k%2)+j*3));
        });
      }else if(i===1){
        const rolling=pad.style===3 && y>.54;
        const hits=rolling ? steps(y>.8?'0123456789abcdef':'1235679abcdef') : phrase(g.hook,'25adf');
        if(y<.28) hits.splice(3);
        const motif=shapes[seed%shapes.length];
        // Strong points resolve to chord tones. Short neighbours come from the key.
        const pool=Array.from({length:48},(_,j)=>j+48).filter(n=>iv.includes(OT.mod(n-root,12)));
        const scale=OT.SCALES[s.major?'major':'minor'].st;
        const target=68+Math.round(x*11)+Math.floor(seed/8)%4-2;
        const anchor=pool.findIndex(n=>n>=target)-1;
        hits.forEach((h,k)=>{
          const answer=b%2 && k>=hits.length/2;
          // An accent every third sixteenth turns against four-on-the-floor.
          const accent=(h+base+seed)%3===0;
          const move=rolling ? (accent?motif[(k+b)%6]-2:-1+(k%2)) : motif[k%6]-2;
          const idx=anchor+(answer&&(!rolling||accent)?-move:move);
          let n=pool[Math.max(0,Math.min(pool.length-1,idx))];
          const gap=(hits[k+1]??16)-h;
          if(!rolling && k && h%4 && gap<=2 && k%2) {
            const dir=answer?-1:1;
            n+=dir;
            if(!scale.includes(OT.mod(n-s.key,12))) n+=dir;
          }
          if(rolling)put(h,n,1,accent?108:54+k%4*5);
          else put(h,n,Math.min(gap,k%3===0?3:2),k%3===0?102:80+(k*7)%14);
        });
      }else if(i===2){
        const hits=track.taps ?? (hypnotic ? steps(g.bass) : techno ? steps(pad.style===7||y<.38?'26ae':y>.72?'1235679abdef':'2367abef') : phrase(g.bass,'1357bf'));
        const bottom=track.patch===6?25:28;
        const low=bottom+OT.mod(root-bottom,12);
        hits.forEach((h,k)=>{
          const pick=(k+seed+(b===3?1:0))%5;
          let leap=0;
          if(track.taps){
            leap=0;
          }else if(hypnotic){
            if(k===3 && (seed+b)%3===1) leap=iv[2];
          }else if(techno){
            if(k===hits.length-1 && (b+seed)%2) leap=iv[2];
            else if(k && k%4===seed%4 && (y>.67||seed%5===1)) leap=12;
          }else if(k){
            if(pick===1) leap=iv[2];
            if(pick===3) leap=12;
            if(pick===4 && x>.45) leap=iv[1];
          }
          const gap=(hits[k+1]??16)-h;
          const gate=track.taps?Math.min(gap,2):techno ? Math.min(gap,4-h%4) : track.patch===2?gap:Math.min(gap,Math.round(5-y*4)+(k===0?1:0));
          put(h,low+leap,gate,techno?(h%4===2?113:84):105-k%3*9);
        });
      }else if(i===4){
        // Ask and answer. Prefer late offbeats clear of a lead attack.
        const chopped=track.patch===1||track.patch===3;
        const patterns=hypnotic?['36e','7ba','69e','3a']:chopped?['36be','279e','6ad','259c']:['3a','69','2b','59'];
        const pool=Array.from({length:29},(_,j)=>j+45).filter(n=>iv.includes(OT.mod(n-root,12)));
        const center=pool.findIndex(n=>n>=((track.patch===3?47:54)+x*7));
        const hits=steps(patterns[(seed+b%2)%patterns.length]);
        for(const [j,h] of hits.entries()){
          if(y<.3&&j>0 || !chopped&&b%2===0&&j===0)continue;
          const busy=k=>pad.attacks?pad.attacks.includes(k):occupied.has(k);
          const start=busy(base+h) && !busy(base+h+1)?h+1:h;
          const note=pool[Math.min(pool.length-1,Math.max(0,center+((seed+b+j)%3)-1))];
          put(start,note,chopped?(j%2?1:2):j===0?3:5,j%2?94:77);
        }
      }else{
        const kick=steps(g.kick);
        if(!techno && seed%3===1) kick.push(11);
        if(!techno && seed%3===2) kick.push(3);
        if(b===3 && y>.45 && !techno) kick.push(14);
        for(const h of new Set(kick)) put(h,36,1,h%4?91:119);
        for(const h of steps(g.snare)) put(h,38,1,108);
        const hats=steps(g.hat);
        if(y>.42) hats.push(...steps(seed%2?'17d':'35b'));
        if(y>.78) hats.push(...steps('13579bdf'));
        if(hypnotic){
          if(y>.4)hats.push(2,10);
          for(const h of steps(b%2?'37e':'69d')) put(h,37,1,h%3===0?94:60);
        }
        for(const h of new Set(hats)) put(h,h%8===6 && x>.46?46:42,1,hypnotic?(h%4===1?98:73):h%2?54:84);
        if(!hypnotic && y>.35) for(const h of steps(['39','7d','2b','5f'][seed%4])) put(h,37,1,72);
        if(b===3 && y>.52) for(const h of [13,15]) put(h,38,1,52+h);
      }
    }
    // Explicit edits override a generated attack at its grid position.
    for(const [key,pitches] of Object.entries(edits)){
      const step=Number(key);
      for(let j=notes.length-1;j>=0;j--) if(notes[j].step===step) notes.splice(j,1);
      for(const {n,len,v} of pitches) notes.push({n,len,v,step,tone:position(pad,step).x});
    }
    notes.sort((a,b)=>a.step-b.step || a.n-b.n);
    notes.forEach((note,j)=>{
      if(i===1)occupied.add(note.step);
      const next=notes.slice(j+1).find(o=>i===1||i===2||i===4||o.n===note.n);
      const end=Math.min(note.step+note.len,next?.step??64);
      // Shared pocket across repetitions, small differences between takes.
      // Keep downbeat kicks on the grid, pull the bass forward and lay the snare back.
      const random=OT.rng(901+seed*107+note.step*29+note.n);
      const loose=[.6,.8,1.5,.4,.7,1,.5,.3,1.9,.45][pad.style];
      const roll=i===0?notes.filter(o=>o.step===note.step && o.n<note.n).length:0;
      const ms=[3+roll*6,7,-4,note.n===38?14:3,11][i]+(random()-.5)*8;
      const shift=i===3&&note.n===36?0:ms*loose*s.bpm/60000;
      note.t=Math.min(offset(note.step+1,s.swing)-.06,Math.max(0,offset(note.step,s.swing)+shift));
      const limit=next?offset(next.step,s.swing)-.038:16;
      const gate=i===2?(track.patch>=4?.94:.8):.85+random()*.09;
      note.d=Math.max(.02,Math.min(limit-note.t,(offset(end,s.swing)-note.t)*gate,16-note.t));
      note.v=Math.min(127,Math.round(note.v*(.92+random()*.1)*(1+.035*Math.sin(note.step*.29))));
    });
    return {name:parts[i],ch:i===3?9:i,notes};
  });
  return {tracks,chords};
}
function midi(s,tracks){
  return OT.writeMidi(tracks,{bpm:s.bpm,beats:16,name:s.name,
    markers:compose(s).chords.map((c,b)=>({t:b*4,text:c.name}))});
}
