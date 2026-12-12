import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const source = path => fs.readFileSync(new URL(path, import.meta.url), 'utf8');
const {OT, compose, scene, scenes, styles, midi, patches, arrange, arc, suggest, expandTracks} = vm.runInNewContext(
  source('../arp-src/theory.js') + '\n' + source('music.js') + '\n'+source('arrange.js')+
  '\n;({OT,compose,scene,scenes,styles,midi,patches,arrange,arc,suggest,expandTracks})', {TextEncoder,structuredClone});

for (const [i] of scenes.entries()) {
  const idea=scene(i);
  const {tracks,beats}=arrange(idea,compose(idea));
  assert.deepEqual(tracks,arrange(idea,compose(idea)).tracks);
  const file=OT.readMidi(midi(idea,tracks));
  assert.equal(file.tracks.length,10);
  assert.ok(Math.abs(file.bpm-idea.bpm)<.001);
  for (const [j,track] of tracks.entries()){
    const parsed=file.tracks[j+1];
    assert.equal(parsed.name,track.name);
    assert.equal(parsed.beats,beats,idea.name+' '+track.name+' '+track.notes.length+' '+parsed.notes.length);
    assert.equal(parsed.drums,j===3||j===5);
    assert.equal(parsed.notes.length,track.notes.length);
    assert.ok(patches[j][idea.tracks[j].patch]);
    for (const note of track.notes) {
      assert.ok(parsed.notes.some(n=>n.n===note.n&&n.v===note.v&&Math.abs(n.t-note.t)<.002&&Math.abs(n.d-note.d)<.003));
    }
  }
}

let count=0;
for(const [style,g] of styles.entries()){
  for(let key=0;key<12;key++)for(const major of [false,true])for(const y of [.04,.62,.96]){
    const s={...scene(0),style,bpm:g.bpm,key,major,x:1-y,y,swing:major?68:50,drift:true};
    s.tracks.forEach((t,i)=>{t.patch=g.sounds[i===5?3:i]??t.patch;t.seed+=key;t.dark=[3,7,9,10].includes(style)});
    const {tracks,chords}=compose(s);
    for(const [i,t] of tracks.entries()){
      assert.ok(t.notes.length);
      const last=new Map();
      for(const {n,t:start,d,v,step} of t.notes){
        assert.ok(Number.isInteger(n)&&n>=0&&n<=127);
        assert.ok(v>=1&&v<=127);
        assert.ok(start>=0&&d>0&&start+d<=16.00001);
        assert.ok((last.get(n)??0)<=start);
        last.set(n,start+d);
        if(i!==3&&i!==5)assert.ok(OT.SCALES[major?'major':'minor'].st.includes(OT.mod(n-key,12)));
        if(i===2){
          const chord=chords[Math.floor(step/16)];
          assert.ok(chord.iv.includes(OT.mod(n-chord.root,12)));
        }
      }
    }
    count++;
  }
}
const s=scene(0);
s.tracks[1].edits[0]=[{n:68,v:100,len:8}];
const before=compose(s);
s.tracks[1].lock={style:s.style,x:s.x,y:s.y,drift:false};
s.style=2;s.drift=true;s.y=.2;
assert.deepEqual(before.tracks[1],compose(s).tracks[1]);
assert.notDeepEqual(before.tracks[3],compose(s).tracks[3]);
assert.equal(before.tracks[1].notes[0].n,68);
console.log(count+' generated ideas checked, '+scenes.length+' MIDI round trips, edits and lock verified.');
const tapped=scene(9);
const bass=compose(tapped).tracks[2].notes;
assert.equal(bass.length,20);
assert.equal(bass[0].n,26);
for(const hit of bass)assert.ok(tapped.tracks[2].taps.includes(hit.step%16));
assert.notEqual(bass[0].n,bass[10].n);

for(const bars of [4,16,32,64]){
  for(let take=0;take<10;take++){
    const idea={...scene(take+6),form:arc(take,bars),take};
    const song=arrange(idea,compose(idea));
    assert.equal(song.beats,4*bars);
    for(const track of song.tracks){
      for(const n of track.notes){
        assert.ok(n.d>0&&n.t>=0&&n.t+n.d<=song.beats+.00001);
        assert.ok(n.v>0&&n.v<128);
      }
    }
  }
}
const voice=scene(15);
voice.vocal={id:'local',bars:2,offset:0};
const intro=arrange(voice,compose(voice));
assert.equal(intro.tracks[4].notes[1].t,8);
assert.equal(intro.tracks[5].notes[0].t,28);
const house=scene(16);
const cut=arrange(house,compose(house));
assert.ok(!cut.tracks[2].notes.some(n=>n.t>16&&n.t<39.95));
assert.ok(cut.tracks[5].notes.some(n=>n.t===40&&n.n===36));
const idea=scene(10);
idea.tracks[2].lock={style:9,x:idea.x,y:idea.y};
const alt=suggest(idea,1,6).state;
assert.equal(JSON.stringify(alt.tracks[2]),JSON.stringify(idea.tracks[2]));
assert.equal(alt.tracks[3].style,10);
assert.equal(idea.tracks[3].style,undefined);
console.log('Verified 40 arrangements, vocal triggers, drop timing and suggestion locks.');

const saved=structuredClone(scene(10));
saved.tracks.length=5;
Object.assign(saved.tracks[3],{mute:true,level:81,patch:6,
  edits:{0:[{n:36,len:1,v:101},{n:42,len:1,v:79}],4:[],8:[{n:38,len:1,v:98}]}});
const upgraded=expandTracks(saved);
assert.equal(expandTracks(upgraded).tracks.length,9);
assert.ok(upgraded.tracks.slice(5).every(t=>t.mute));
assert.equal(upgraded.tracks[5].level,81);
assert.equal(upgraded.tracks[5].patch,6);
assert.deepEqual(upgraded.tracks[5].edits,{0:[{n:36,len:1,v:101}],4:[],8:[]});
assert.equal(upgraded.tracks[3].edits[0].length,1);
upgraded.tracks[5].mute=false;
const split=compose(upgraded);
assert.ok(upgraded.tracks[3].mute);
assert.ok(split.tracks[3].notes.every(n=>n.n!==36));
assert.ok(split.tracks[5].notes.every(n=>n.n===36&&n.step!==4&&n.step!==8));
assert.equal(split.tracks[5].notes[0].v,101);

const rift=scene(36);
const arranged=arrange(rift,compose(rift));
const [riser,fall,candy]=arranged.tracks.slice(6);
assert.equal(riser.notes[0].step+riser.notes[0].len,20*16);
assert.ok(fall.notes.some(n=>n.step===20*16));
assert.ok(candy.notes.length>1&&candy.notes.length<32);
for(const lane of [riser,fall]){
  const parsed=OT.readMidi(midi(rift,[lane])).tracks[1];
  assert.ok(parsed.cc.some(c=>c.cc===6&&c.v===12));
  assert.ok(parsed.pb.some(p=>lane===riser?p.v>2000:p.v< -2000));
  assert.equal(parsed.pb.at(-1).v,0);
}
rift.tracks[6].placements={0:true,4:false};
const edited=arrange(rift,compose(rift));
assert.equal(edited.tracks[6].notes.length,1);
assert.equal(edited.tracks[6].notes[0].step+edited.tracks[6].notes[0].len,6*16);
assert.deepEqual(edited.tracks[8],candy);
assert.deepEqual(edited.tracks[5],arranged.tracks[5]);
assert.equal(patches[5].length,16);
console.log('Verified five-track migration, kick independence, section placements and pitch bends.');
