// Four bars. Patterns are sixteenth-note positions in hexadecimal.
// Notes carry both a grid address for editing and performed timing for audio and MIDI.
const KICK=5, RISE=6, FALL=7, CANDY=8;
const parts = ['Chords','Melody','Bass','Drums','Voice','Kick','Riser','Downlifter','Ear candy'];
const patches = [
  ['Velvet keys','Analog pad','Dub stab','Soft organ','Halo pad','Dub fog','Felt','Slow brass','Choir pad'],
  ['Glass pluck','Silk lead','FM bell','Marimba','Prism saw','Rotor','Oxide','Wire','Reed','Glass bow'],
  ['Round sub','Rubber bass','Deep 808','Reese','Pressure','Rumble','Knock','Undercut','Cavern','Roller','Furnace','Sine fold','Plasma'],
  ['Studio 909','Dusty kit','Warehouse','Trap kit','Piston','Concrete','Carbon','Shards','Dry wood','Tape kit'],
  ['Air choir','Vowel cut','Whisper','Low chant','Vapour','Hushed','Monks','Fracture'],
  ['Studio 909','Dusty','Warehouse','Trap','Piston','Concrete','Carbon','Basalt','Dusk 808','Punch','Iron','Felt kick','Vault','Overload','Tight 909','Aftershock'],
  ['Spiral','Reverse keys','Ratchet','Suction','Orbit up','Tape pull'],
  ['Brake','Glass fall','Afterglow','Ricochet','Sub dive','Flare'],
  ['Relay clicks','Bottle taps','Dust flecks','Dub ping','Skip','Ice chips']
];
const styles = [
  // name, tempo, swing, sounds, kicks, backbeats, hats, bass, chord rhythm, hook
  ['Deep House',122,55,'0000','048c','4c','26ae','267ae','06c','0369ce'],
  ['UK Garage',132,61,'2110','07a','4c','236aef','0369bf','039','136abf'],
  ['Hip Hop',92,59,'0201','069','4c','02468ace','069d','0a','0357ac'],
  ['Melodic Techno',123,51,'56954','048c','4c','26ae','2367abef','08','03679ce'],
  ['Trap',144,53,'1223','06b','8','02468ace','06be','0','0378bd'],
  ['Afro House',118,56,'0300','048c','3b','269e','369ce','039','0368be'],
  ['Drum & Bass',172,51,'2132','0a','4c','02468ace','036ac','06','0236ac'],
  ['Peak Techno',138,50,'55754','048c','4c','26ae','26ae','06c','039e'],
  ['Lo-fi Hip Hop',80,62,'0201','079','4c','0268ae','079e','09','0369be'],
  ['Hypnotic Techno',142,52,'55864','048c','4c','13579bdf','159d','0','36bd'],
  ['Tech House',128,56,'55954','048c','4c','26ae','2679be','3a','36ad']
].map(([name,bpm,swing,sounds,kick,snare,hat,bass,chord,hook]) =>
  ({name,bpm,swing,sounds:[...sounds].map(Number).concat(sounds.length===4?[bpm>=130?1:0]:[]),kick,snare,hat,bass,chord,hook}));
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
  ['Knock Code',7,2,132,3,'24640',.58,.5,20,'Tuned offbeats'],
  ['Black Current',9,5,140,0,'55864',.32,.68,29,'Hypnotic techno'],
  ['Cold Press',7,5,138,0,'55754',.41,.56,19,'Sub & drive'],
  ['Sublevel',9,9,142,0,'55854',.2,.46,51,'Rumble & air'],
  ['Fault Line',3,4,125,0,'56954',.37,.54,40,'Dub techno'],
  ['Red Shift',7,2,134,0,'55964',.49,.77,24,'Rolling pressure'],
  ['Afterimage',9,9,140,0,'55854',.42,.61,36,'Voice first'],
  ['Cut Loose',10,7,128,0,'55954',.58,.65,26,'Tech house drop'],
  // Extended presets specify a form seed, length and muted lanes after the label.
  ['Dust Tunnel',9,4,137,3,'55764',.24,.47,27,'Dry pulse',11,64,[0,4]],
  ['Low Tide',9,7,135,0,'56854',.31,.31,58,'Sub swell',17,16,[1]],
  ['Steel Room',7,3,144,3,'55764',.55,.82,18,'Tight warehouse',23,32,[4]],
  ['Drift Glass',3,2,122,4,'56854',.45,.42,58,'Slow echo',18,64,[4]],
  ['Copper Sky',3,8,124,3,'46954',.6,.59,42,'Wide chords',9,32,[4]],
  ['Latch',10,6,127,3,'55754',.46,.52,19,'Skipped downbeat',21,16,[0,4]],
  ['Velour',10,5,129,0,'25954',.38,.68,24,'Late stabs',15,32,[4]],
  ['Vinyl Haze',0,2,119,1,'05704',.28,.41,43,'Smoky keys',26,16,[1,4]],
  ['Deep End',0,8,123,7,'56054',.36,.62,54,'Dub chords',13,32,[4]],
  ['Rosewood',5,4,116,2,'53904',.32,.42,46,'Three against four',14,16,[4]],
  ['Sundown',5,11,120,9,'06704',.27,.7,35,'Syncopated keys',27,32,[1]],
  ['Night Bus',1,5,134,3,'55754',.24,.37,23,'Two-step sub',20,16,[4]],
  ['Underpass',1,8,136,9,'56904',.55,.68,34,'Swing & echo',12,32,[0]],
  ['Half Light',6,4,172,3,'56864',.23,.56,54,'Half-time drift',16,32,[1,4]],
  ['Crossfade',6,5,174,7,'46354',.42,.84,36,'Reese breaks',24,16,[4]],
  ['Side Street',2,5,88,1,'00214',.31,.49,18,'Dusty backbeat',22,16,[1,4]],
  ['Cassette',8,7,77,2,'06014',.19,.33,37,'Loose keys',10,16,[4]],
  ['Back Row',4,3,146,3,'56234',.32,.66,26,'Half-time 808',8,32,[4]],
  ['Dead Air',4,5,138,4,'05234',.28,.34,31,'Sparse trap',25,16,[1]],
  // Sound banks may also specify kick, riser and downlift independently.
  ['Rift',9,5,140,0,[5,7,10,7,5,7,0,3],.38,.68,35,'Iron pulse & spiral',10,32,[4]],
  ['Low Mass',9,4,137,0,[8,5,8,9,6,12,3,2],.24,.49,47,'Choir & suction',13,64,[1]],
  ['Razor',7,3,144,0,[7,7,12,7,7,13,2,0],.48,.76,22,'Accelerating stabs',21,32,[0,4]],
  ['Shutter',7,7,136,0,[5,8,10,9,4,10,5,4],.28,.61,20,'Metal & tape',14,16,[1,4]],
  ['Half Moon',3,2,125,7,[8,9,11,8,5,15,1,1],.53,.61,54,'Reversed harmony',12,32,[4]],
  ['Warm Front',3,8,123,3,[7,8,10,9,5,14,4,2],.4,.4,35,'Brass & bowed lead',19,64,[4]],
  ['Slip Joint',10,5,129,0,[6,7,9,8,7,9,2,3],.56,.67,25,'Clipped vocal groove',26,16,[0]],
  ['Trick Light',10,7,127,0,[5,8,12,7,5,14,3,5],.37,.72,31,'Rubber & reverse',22,32,[4]],
  ['Silhouette',0,2,119,1,[6,9,11,9,6,11,1,2],.25,.36,48,'Felt house',11,16,[4]],
  ['Kindling',5,4,117,6,[7,7,10,8,5,9,4,1],.45,.54,31,'Wood & wire',21,32,[1]],
  ['Dark Room',1,5,133,4,[6,8,12,9,7,7,5,3],.41,.63,22,'Two-step pressure',12,32,[1]],
  ['Vector',6,7,172,3,[8,7,10,7,4,9,0,0],.32,.81,32,'Broken stabs',24,16,[4]],
  ['Basement',2,9,90,4,[6,8,11,9,5,11,1,5],.32,.41,18,'Tape & felt',10,16,[1,4]],
  ['Half Speed',4,5,140,3,[8,9,12,7,6,8,5,4],.26,.55,36,'808 & haze',18,32,[4]],
  ['Night Mail',8,3,79,6,[6,7,11,8,5,11,1,1],.24,.32,27,'Dusty keys',19,16,[1,4]]
];
function baseScene(index){
  const [name,style,key,bpm,prog,sounds,x,y,space]=scenes[index];
  if(index>=17){
    const [take,bars,muted]=scenes[index].slice(10);
    const dark=[3,7,9,10].includes(style);
    const degrees=dark&&style!==3?[0,0,0,0]:[...progressions[prog]];
    return {name,style,key,bpm,major:false,swing:styles[style].swing,
      space,x,y,drive:55,pump:80,drift:false,degrees,form:arc(take,bars),take,
      tracks:parts.slice(0,5).map((_,i)=>({dark,patch:Number(sounds[i]),seed:take+7*i,
        taps:null,mute:muted.includes(i),lock:null,edits:{}}))};
  }
  if(index>=10){
    const [muted,drive,pump,degrees]=[
      [[4],63,83,[0,0,0,0]],
      [[0,1,4],78,90,[0,0,0,0]],
      [[0,1],49,74,[0,0,0,0]],
      [[4],41,74,[0,0,5,5]],
      [[0,4],80,86,[0,0,0,0]],
      [[],63,85,[0,0,0,0]],
      [[4],74,86,[0,0,0,0]]
    ][index-10];
    return {name,style,key,bpm,major:false,swing:styles[style].swing,
      space,x,y,drive,pump,drift:false,degrees,form:index===15?entrance():index===16?cutaway():arc(index-10),take:index-10,tracks:parts.slice(0,5).map((_,i)=>({
        dark:true,patch:Number(sounds[i]),seed:3*i+index-10,taps:null,
        mute:muted.includes(i),lock:null,edits:{}
      }))};
  }
  const rhythmOnly=['Pressure Drop','Knock Code','Undertow'].includes(name);
  const vocal=['Night Signal','Ghost Choir','Undertow'].includes(name);
  const tracks=parts.slice(0,5).map((part,i)=>{
    const mute=(rhythmOnly && i<2) || (name==='Ghost Choir' && part==='Melody') ||
      (part==='Voice' && !vocal);
    const taps=name==='Knock Code' && part==='Bass' ? [2,6,9,10,14] : null;
    return {patch:Number(sounds[i]??0),seed:i*9+index*11,taps,mute,lock:null,edits:{}};
  });
  return {name,style,key,bpm,major:name==='Knock Code',swing:styles[style].swing,
    space,x,y,drift:false,degrees:[...progressions[prog]],tracks};
}
// Five-lane sessions stored the kick in Drums. Preserve per-step overrides,
// including an empty step (an intentional rest), and keep new FX muted on load.
function expandTracks(s,index=null){
  if(s.tracks.length===parts.length)return s;
  const drums=s.tracks[3], kick=structuredClone(drums);
  for(const [step,group] of Object.entries(drums.edits)){
    kick.edits[step]=group.filter(n=>n.n===36);
    drums.edits[step]=group.filter(n=>n.n!==36);
  }
  const sounds=index==null?[]:scenes[index][5];
  kick.patch=sounds[5]??drums.patch;
  s.tracks.push(kick);
  for(const i of [RISE,FALL,CANDY]){
    const seed=(index??0)+i;
    s.tracks.push({patch:sounds[i]??seed%6,seed,mute:index==null||!s.form?.length,
      lock:null,edits:{},level:i===RISE?73:i===FALL?68:62});
  }
  return s;
}
function scene(index){return expandTracks(baseScene(index),index)}
const initial = () => scene(36);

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
    const {seed,edits}=track, pad=track.lock || (track.style==null?s:{...s,style:track.style}), g=styles[pad.style];
    const notes=[];
    let prev;
    for(let b=0;b<4;b++){
      const {iv,root}=chords[b], base=b*16;
      const {x,y}=position(pad,base+8);
      const put=(step,n,len,v)=>{
        const start=base+step;
        notes.push({step:start,n,len:Math.min(16-step,len),v,tone:position(pad,start).x});
      };
      if(i===KICK){
        const hits=steps(g.kick);
        if(!track.dark&&![3,7,9].includes(pad.style)){
          if(seed%3===1)hits.push(11);
          if(seed%3===2)hits.push(3);
          if(b===3&&y>.45)hits.push(14);
        }else if(track.fill!=null){
          if(track.fill===1&&b%2)hits.push(14);
          if(track.fill===2&&b===3)hits.splice(3,1,11,14);
          if(track.fill===3&&b===1)hits.push(7);
        }
        for(const h of new Set(hits))put(h,36,1,h%4?91:119);
        continue;
      }
      if(i>=RISE){
        // The source phrase ends in a lift and opens on a response.
        if(i===RISE&&b===3){
          const len=[16,12,8][seed%3];
          put(16-len,48+chords[0].root,len,97);
        }
        if(i===FALL&&b===0)put(0,48+root,[6,10,14][seed%3],99);
        if(i===CANDY){
          const rng=OT.rng(79+seed*283+b);
          const h=[3,6,9,11,14][Math.floor(rng()*5)];
          put(h,60+root+(b%2?iv[2]:0),2,64+Math.floor(rng()*34));
          if(h<=11&&rng()<.5)put(h+3,60+root,1,53);
        }
        continue;
      }
      if(track.dark){
        technoBar({i,b,track,x,y,style:pad.style,root,iv,put});
        continue;
      }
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
      const next=notes.slice(j+1).find(o=>i===1||i===2||i>=4||o.n===note.n);
      const end=Math.min(note.step+note.len,next?.step??64);
      // Shared pocket across repetitions, small differences between takes.
      // Keep downbeat kicks on the grid, pull the bass forward and lay the snare back.
      const random=OT.rng(901+seed*107+note.step*29+note.n);
      const loose=[.6,.8,1.5,.4,.7,1,.5,.3,1.9,.45,.74][pad.style];
      const roll=i===0?notes.filter(o=>o.step===note.step && o.n<note.n).length:0;
      const ms=([3+roll*6,7,-4,note.n===38?14:3,11][i]??0)+(random()-.5)*8;
      const shift=i>=KICK?0:ms*loose*s.bpm/60000;
      note.t=i>=RISE?note.step/4:Math.min(offset(note.step+1,s.swing)-.06,Math.max(0,offset(note.step,s.swing)+shift));
      const limit=next?offset(next.step,s.swing)-(track.dark&&i===2?.016:.038):16;
      const gate=i===2 && track.dark ? .995 : i===2?(track.patch>=4?.94:.8):.85+random()*.09;
      note.d=i>=RISE?(end-note.step)/4-.01:Math.max(.02,Math.min(limit-note.t,(offset(end,s.swing)-note.t)*gate,16-note.t));
      if(!edits[note.step])note.v=Math.min(127,Math.round(note.v*(.92+random()*.1)*(1+.035*Math.sin(note.step*.29))));
    });
    return {name:parts[i],ch:i===3||i===KICK?9:i,notes};
  });
  if(s.vocal){
    const interval=s.vocal.bars*4;
    tracks[4].notes=[];
    for(let t=0;t<16;t+=interval){
      tracks[4].notes.push({step:t*4,t,n:60,d:interval-.01,len:interval*4,v:98,tone:.5,clip:s.vocal});
    }
  }
  return {tracks,chords};
}
function midi(s,tracks){
  const {beats,markers}=arrange(s,compose(s));
  return OT.writeMidi(tracks.map(track=>withBends(s,track)),{bpm:s.bpm,beats,name:s.name,markers});
}

// A repeating pedal and interlocking percussion carry techno phrases.
// The pad primarily changes accents, articulation and timbre. Pitch stays scarce.
function technoBar({i,b,track,x,y,style,root,iv,put}){
  const seed=track.seed;
  const melodic=style===3, peak=style===7, house=style===10;
  const low=26+OT.mod(root-26,12);
  const rotate=(bank)=>bank[seed%bank.length];
  if(i===2){
    // Leave the downbeat to the kick. Pickups shorten the preceding bass gate.
    const rolls=track.patch===9;
    const pattern=rolls?rotate(['2367abef','267abe','236aef','267aef']):
      peak?rotate(['26ae','26abe','267ae','236ae']):rotate(['159d','169d','259d','15ad']);
    const houseLine=rotate(['2679be','2369ae','257abe','267ad']);
    const hits=track.taps??steps(house?houseLine:pattern);
    for(const [k,h] of hits.entries()){
      const pickup=!track.taps && h%4===3;
      const gate=Math.min(house?2:4-h%4,(hits[k+1]??16)-h);
      const accent=(h+16*b+seed)%3===0;
      const turn=!track.taps && b===3 && h>=14 && y>.72;
      const jump=house&&!track.taps&&h===9&&b%2?12:turn?iv[2]:0;
      put(h,low+jump,gate,pickup?78:accent?118:107);
    }
  }else if(i===3){

    const hats=new Set([2,6,10,14]);
    if(y>.31)for(const h of steps(rotate(['37bf','159d','359f','179b'])))hats.add(h);
    if(y>.63)for(const h of steps('13579bdf'))hats.add(h);
    for(const h of hats){
      const off=h%4===2, accent=(16*b+h+seed)%3===0;
      put(h,off && (h%8===6||y>.6)?46:42,1,off?95:accent?73:44);
    }
    for(const h of steps(rotate(['39e','16b','37a','259'])))put(h,37,1,h%2?78:49);
    if(peak||melodic||house)for(const h of [4,12])put(h,38,1,peak?93:70);
    else if(b%2)put(12,38,1,58);
    if(b===3&&y>.76)put(15,38,1,49);
  }else if(i===1){
    if(house){
      for(const h of steps(rotate(b%2?['36a','39b','69d']:['3b','6a','5b']))){
        put(h,low+12+(h===6?iv[2]:0),h<8?2:3,h<8?108:87);
      }
      return;
    }
    // A three- or five-step accent cycle crosses bar lines. The last bar
    // drops out early so the return of the motif has weight.
    const period=melodic?5:3;
    const phase=seed%period;
    for(let h=0;h<16;h++){
      const pulse=b*16+h+phase;
      if(b===3&&h>10)break;
      const main=pulse%period===0;
      if(!main && !(y>.65 && pulse%8===5))continue;
      if(y<.37 && pulse%(period*2)!==0)continue;
      const lift=melodic && pulse%15===10?iv[1]:x>.58&&pulse%12===6?iv[2]:0;
      const accent=(Math.floor(pulse/period)+seed)%4===0;
      put(h,low+(melodic?24:12)+lift,main?(melodic?4:2):1,main?(accent?108:82):51);
    }
  }else if(i===0){
    const hits=steps(rotate(melodic?['2b','39','6d','1a']:['6','b','3','9']));
    if(!house && !melodic && b%2===0 && y<.8)return;
    for(const h of hits)for(const degree of [0,1,3]){
      put(h,low+24+iv[degree],melodic?4:2,degree===0?78:66);
    }
  }else{
    // Breathy, off-axis texture, distant from the sub register.
    const hits=steps(b%2?rotate(['036','037','059','269']):rotate(['039c','036b','05a','258b']));
    for(const [j,h] of hits.entries()){
      const end=j===hits.length-1;
      put(h,low+24+(j===1?iv[1]:0),end?4:2,end?103:j===0?94:73);
    }
  }
}
