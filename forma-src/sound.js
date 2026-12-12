// Uploaded audio is held in this tab only. Session/snapshot data stores
// trim and trigger settings, never the audio bytes.
const localVoices=new Map();
// The same voices, timing and effects run in the interactive and offline contexts.
function bus(ctx, s, volume=1) {
  const node=(type,to,settings={})=>{
    const n=ctx['create'+type]();
    for(const [k,v] of Object.entries(settings)) {
      if(n[k] instanceof AudioParam) n[k].value=v;
      else n[k]=v;
    }
    n.connect(to);
    return n;
  };
  const out=node('Gain',ctx.destination,{gain:volume});
  // Soft knee above -2 dBFS leaves room for strong combined transients.
  const ceiling=Float32Array.from({length:4097},(_,k)=>{
    const x=(k-2048)/1024;
    return Math.abs(x)<=.79?x:Math.sign(x)*(.79+.15*Math.tanh((Math.abs(x)-.79)/.15));
  });
  const safe=node('WaveShaper',out,{curve:ceiling});
  const mix=node('DynamicsCompressor',node('Gain',safe,{gain:.5}),{threshold:-12,knee:9,ratio:4,attack:.004,release:.16});
  const room=node('Gain',mix,{gain:s.space/140});
  const noise=ctx.createBuffer(1,ctx.sampleRate,ctx.sampleRate);
  const ir=ctx.createBuffer(2,Math.floor(ctx.sampleRate*1.65),ctx.sampleRate);
  const random=OT.rng(809);
  const white=noise.getChannelData(0);
  for(let i=0;i<white.length;i++) white[i]=random()*2-1;
  for(let c=0;c<2;c++){
    const d=ir.getChannelData(c);
    let z=0;
    for(let i=0;i<d.length;i++){
      z=.67*z+.33*(random()*2-1);
      if(i>ctx.sampleRate*.018) d[i]=z*(1-i/d.length)**4;
    }
  }
  const reverb=node('Convolver',room,{buffer:ir});
  const delay=node('Delay',room,{delayTime:45/s.bpm});
  const repeats=node('BiquadFilter',delay,{frequency:2800});
  delay.connect(node('Gain',repeats,{gain:.28}));
  const driveCurve=Float32Array.from({length:2049},(_,j)=>Math.tanh(3.2*(j/1024-1)));
  const sheen=node('BiquadFilter',mix,{type:'highshelf',frequency:1260,gain:4});
  const channels=parts.map((_,i)=>{
    const level=[1.88,1.6,.91,1,1.96,1,1,1,1.22][i];
    const channel=node('Gain',node('Gain',sheen,{gain:level}));
    channel.gain.value=(s.tracks[i].level??100)/100;
    if(i!==2&&i!==KICK) channel.connect(node('Gain',reverb,{gain:[.88,1.08,0,.24,1.85,0,1.45,1.8,1.63][i]}));
    if(i===1||i===4||i===CANDY) channel.connect(node('Gain',delay,{gain:i===4?1.32:.78}));
    return channel;
  });
  const rack=technoRack(ctx,node,channels,s.bpm,room);
  function hit(i,n,t,d,patch,drive=s.drive??60){
    if(n.clip){
      const buffer=localVoices.get(n.clip.id);
      if(!buffer)return;
      const duration=Math.min(d,buffer.duration-n.clip.offset);
      if(duration<=0)return;
      const hp=node('BiquadFilter',channels[4],{type:'highpass',frequency:145});
      const amp=node('Gain',hp);
      const gain=n.v/110*.27;
      amp.gain.setValueAtTime(0,t);
      amp.gain.linearRampToValueAtTime(gain,t+Math.min(.004,duration/3));
      amp.gain.setValueAtTime(gain,t+duration-Math.min(.04,duration/3));
      amp.gain.linearRampToValueAtTime(0,t+duration);
      node('BufferSource',amp,{buffer}).start(t,n.clip.offset,duration);
      return;
    }
    if(i>=RISE)return transition(node,channels[i],i,n,t,d,patch);
    const extended=i===0&&patch>=6||i===1&&patch>=7||i===4&&patch>=5;
    if(!extended&&patch>=[5,5,7,5,4,5][i])return rack.hit(i,n,t,d,patch,drive);
    const vel=n.v/110, pitch=OT.hz(n.n), bright=.45+n.tone*1.18;
    const pan=i===3&&n.n===42?(n.step%4===1?-.7:.7):i===0?(n.n%7-3)*.22:i===1?.32*Math.sin(n.step):i===3&&n.n>40?.36:0;
    const dest=node('StereoPanner',channels[i],{pan});
    // Each partial has its own transient, sustain and release.
    function partial(type,f,level,attack,decay,sustain,hold,release,to=dest,start=t,bend=0){
      const amp=node('Gain',to), peak=level*vel;
      const a=amp.gain;
      const stop=start+hold+release;
      a.setValueAtTime(0,start);
      a.linearRampToValueAtTime(peak,start+attack);
      a.exponentialRampToValueAtTime(Math.max(.00001,peak*sustain),start+Math.min(hold,attack+decay));
      a.exponentialRampToValueAtTime(.00001,stop);
      if(type==='noise'){
        const src=node('BufferSource',amp,{buffer:noise});
        src.start(start,(n.step%7)*.043); src.stop(stop);
        return;
      }
      const osc=node('Oscillator',amp,{type,frequency:f});
      if(bend){
        osc.frequency.setValueAtTime(f*bend,start);
        osc.frequency.exponentialRampToValueAtTime(f,start+Math.min(.075,hold));
      }
      osc.start(start); osc.stop(stop+.002);
      return osc;
    }
    const filter=(type,frequency,Q=.7)=>node('BiquadFilter',dest,{type,frequency,Q});
    if(extended&&i===0){
      const felt=patch===6,brass=patch===7;
      const a=Math.min(d*.45,felt?.004:brass?.055:.19);
      const lp=filter('lowpass',felt?1450:460,brass?1.5:.75);
      if(!felt)lp.frequency.exponentialRampToValueAtTime(bright*(brass?1680:980),t+d*.62);
      partial(brass?'sawtooth':'sine',pitch,.071,a,.24,felt?.23:.74,d,felt?.27:.45,lp,t,brass?.981:1);
      partial(felt?'sine':'triangle',pitch*(felt?2.006:.994),.038,a,.16,felt?.07:.54,d,.37,lp);
      partial('sine',pitch*(felt?3.017:brass?2:3),.02,a,.12,felt?.01:.29,d,.24,lp);
      if(felt)partial('noise',0,.055,.001,.018,.02,.025,.02,lp);
    }else if(extended&&i===1){
      const wire=patch===7,reed=patch===8;
      const attack=Math.min(.42*d,wire?.002:reed?.022:.083);
      const lp=filter('lowpass',pitch*(wire?6:reed?3:4)*bright,reed?2:.83);
      lp.frequency.exponentialRampToValueAtTime(pitch*1.35,t+d);
      const lead=partial(reed?'square':'triangle',pitch,.114,attack,.12,wire?.13:.62,d,wire?.14:.32,lp,t,wire?1.08:.975);
      partial('sine',pitch*(wire?3.01:2),pitch*(wire?1.3:.36),attack,.12,.19,d,.11,lead.frequency);
      partial('sine',pitch*(wire?2.003:1.006),.067,attack,.13,wire?.03:.57,d,.21,lp);
    }else if(i===4){
      // A voiced excitation and an aspirated onset through three moving formants.
      // The unvoiced component is stronger at the beginning of each syllable.
      const forms=[[370,970,2580],[670,1160,2750],[485,1840,2540],[320,2180,3010]];
      const from=forms[(n.step+patch)%4], to=forms[(n.step+patch+1)%4];
      const air=patch===2||patch===5, chop=patch===1||patch===7;
      const duration=patch===7?Math.min(.083,d):chop?Math.min(.18,d):d;
      const throat=patch===6?.73:patch===5?.84:patch===7?1.19:1;
      const fundamental=patch===6?pitch*.5:pitch;
      const attack=Math.min(duration*.35,chop?.009:.038);
      for(const sign of [-1,1]){
        const spread=node('StereoPanner',channels[i],{pan:sign*.71});
        const source=ctx.createGain();
        for(let band=0;band<3;band++){
          const level=node('Gain',spread,{gain:[1.2,.83,.62][band]});
          const resonator=node('BiquadFilter',level,{type:'bandpass',Q:[5,9,13][band]});
          const f=resonator.frequency;
          f.setValueAtTime(from[band]*throat*(1+sign*.018),t);
          f.exponentialRampToValueAtTime(to[band]*throat*(1+sign*.018),t+duration*.85);
          source.connect(resonator);
        }
        const start=t+(sign===1?.012:0);
        const osc=partial('sawtooth',fundamental*(1+sign*.005),patch===5?.028:air?.058:patch===6?.22:.139,attack,duration*.66,.63,duration,.13,source,start,.946);
        const lfo=node('Oscillator',node('Gain',osc.frequency,{gain:pitch*.008}),{frequency:5.2+sign*.13});
        lfo.start(start);lfo.stop(start+duration+.15);
        partial('noise',0,air?.21:.06,.008,.072,air?.45:.06,duration,.088,source,start);
      }
    }else if(patch===4 && i<2){
      const pad=i===0;
      const rise=pad?Math.min(.086,d*.48):.004;
      const hold=pad?d:Math.min(d,.31);
      const release=pad?.48:.112;
      const swell=.68+.32*Math.sin(Math.PI*n.step/32);
      for(const sign of [-1,1]){
        const spread=node('StereoPanner',channels[i],{pan:sign*(pad?.84:.68)});
        const lp=node('BiquadFilter',spread,{type:'lowpass',Q:pad?.72:1.55});
        lp.frequency.setValueAtTime(pad?440:Math.min(8800,pitch*bright*7*vel**2+1450),t);
        if(pad)lp.frequency.exponentialRampToValueAtTime(1900*bright*swell,t+hold*.66);
        lp.frequency.exponentialRampToValueAtTime(pad?600:pitch*1.35,t+hold);
        const ratio=1+sign*(pad?.0048:.0031);
        partial('sawtooth',pitch*ratio,pad?.037:.067,rise,.17,pad?.69:.29,hold,release,lp);
        partial('sawtooth',pitch*2/ratio,pad?.012:.028,rise,.12,.17,hold,release,lp);
      }
      partial('sine',pitch,pad?.026:.069,rise,.18,.52,hold,release);
    }else if(i===2 && patch===6){
      // Three octaves: brief drum-like transient above a slower sub.
      partial('sine',pitch,.24,Math.min(.045,d*.6),.14,.91,d,.034,dest,t,1.018);
      partial('sine',pitch*2,.32,.008,.18,.58,d,.031,dest,t,1.19);
      partial('triangle',pitch*4,.142*bright,.002,.088,.26,d,.027,dest,t,1.11);
      partial('sine',pitch*3,.085,.003,.13,.36,d,.04);
      partial('noise',0,.073,.001,.025,.02,.026,.008,filter('bandpass',820,1.3));
    }else if(i===2 && patch===5){
      // A pitched room tail. Stagger three early reflections, low-pass their
      // saturated sum and let the next kick reclaim the bottom octave.
      const rise=Math.min(.09,d*.62);
      const lp=filter('lowpass',310*bright,1);
      const roomTail=node('WaveShaper',node('Gain',lp,{gain:.26}),{curve:driveCurve});
      partial('sine',pitch,.24,rise,d,.84,d,.035,dest,t,1.07);
      for(const [delayMs,ratio,level] of [[0,1,.32],[24,2.01,.18],[51,2.97,.095]]){
        const delay=Math.min(delayMs/1000,d*.45);
        partial('triangle',pitch*ratio,level,Math.min(rise,d-delay),d*.34,.57,d-delay,.024,roomTail,t+delay,1.21);
      }
      partial('noise',0,.32,rise,d,.48,d,.02,roomTail);
    }else if(i===2 && patch===4){
      // A stable sub with an independently saturated, moving overtone layer.
      partial('sine',pitch,.36,.009,.105,.87,d,.028,dest,t,1.025);
      const hp=filter('highpass',pitch*1.85);
      const lp=node('BiquadFilter',hp,{type:'lowpass',Q:1.5});
      lp.frequency.setValueAtTime(1300*bright*vel,t);
      lp.frequency.exponentialRampToValueAtTime(270*bright,t+Math.min(.14,d));
      const shaper=node('WaveShaper',node('Gain',lp,{gain:.145}),{curve:driveCurve,oversample:'2x'});
      partial('sawtooth',pitch,.56,.003,.13,.36,d,.024,shaper,t,1.09);
      partial('triangle',pitch*3,.225,.004,.094,.28,d,.026,shaper);
    }else if(i===0){
      const pad=patch===1,stab=patch===2,organ=patch===3;
      const lp=filter('lowpass',2200);
      lp.frequency.setValueAtTime((stab?4800:2400)*bright,t);
      lp.frequency.exponentialRampToValueAtTime((pad?1100:580)*bright,t+.28);
      const gate=stab?Math.min(.14,d):d;
      const a=pad?Math.min(.09,gate*.6):.007;
      partial(pad||stab?'sawtooth':'sine',pitch,.057,a,.35,organ?.84:.46,gate,pad?.59:.26,lp);
      partial(pad?'sawtooth':'triangle',pitch*(pad?1.005:1.999),.024,a,.2,organ?.69:.17,gate,.26,lp);
      partial('sine',pitch*(organ?3:4.012),.015*vel,.002,.1,.036,gate,.12,lp);
    }else if(i===1){
      const lead=patch===1, bell=patch===2, wood=patch===3;
      const lp=filter('lowpass',3500*bright,1);
      lp.frequency.exponentialRampToValueAtTime(1100*bright,t+.18);
      const hold=lead?d:Math.min(d,wood?.115:.32);
      const osc=partial(lead?'triangle':'sine',pitch,.115,.005,.23,lead?.79:.24,hold,bell?.65:.24,lp,t,lead?.966:1.006);
      partial('sine',pitch*(bell?2.708:wood?3.96:2.005),pitch*(bell?2:.49)*bright,.002,.105,.015,hold,.09,osc.frequency);
      partial('sine',pitch*1.003,.028,.009,.15,.25,hold,.19,lp);
    }else if(i===2){
      const lp=filter('lowpass',600,patch===1?3:.8);
      lp.frequency.setValueAtTime((patch===1?1650:750)*bright,t);
      lp.frequency.exponentialRampToValueAtTime(Math.max(120,pitch*2.35),t+.126);
      partial('sine',pitch,.233,.005,.28,.74,d,.046,lp,t,patch===2?1.45:1.04);
      partial(['triangle','square','triangle','sawtooth'][patch],pitch*(patch===3?.993:1),.093,.003,.16,.51,d,.04,lp);
      partial('sine',pitch*2,.059,.002,.12,.19,d,.03,lp);
    }else{
      const dust=patch===1;
      if(n.n===36){
        if(patch===4){
          const osc=partial('sine',45,.64,.001,.21,.65,.205,.048);
          osc.frequency.setValueAtTime(164,t);
          osc.frequency.exponentialRampToValueAtTime(90,t+.032);
          osc.frequency.exponentialRampToValueAtTime(51,t+.136);
          osc.frequency.exponentialRampToValueAtTime(44,t+.216);
          partial('triangle',132,.17,.002,.073,.06,.09,.04,dest,t,2);
          partial('noise',0,.17,.001,.014,.025,.02,.008,filter('lowpass',4800));
          return;
        }
        const f=[51,63,47,54][patch];
        partial('sine',f,.54,.002,.17,.38,dust?.135:.19,.10,dest,t,3.3);
        partial('triangle',f*2,.085,.001,.075,.02,.08,.04,dest,t,2.4);
        partial('noise',0,.085,.001,.008,.01,.01,.008,filter('lowpass',3300));
      }else if(n.n===38){
        partial('triangle',dust?164:193,.138,.002,.115,.05,.12,.06,dest,t,1.26);
        const band=filter('bandpass',dust?2100:3100,.63);
        for(let j=0;j<3;j++) partial('noise',0,.18,.001,.08,.11,j===2?.13:.01,.068,band,t+j*.009);
      }else if(n.n===37){
        partial('sine',485,.087,.001,.026,.07,.029,.03,dest,t,1.1);
        partial('triangle',1570,.06,.001,.017,.05,.02,.03);
      }else{
        const hp=filter('highpass',dust?5200:7300);
        const len=n.n===46?.164:.047;
        partial('noise',0,.157,.001,len,.058,len,len*.58,hp);
        partial('square',6190,.008,.001,len,.025,len,.017,hp);
      }
    }
  }
  return {hit,out,room,channels,duck:rack.duck};
}

async function renderAudio(s,tracks,solo=-1){
  const sr=44100, beat=60/s.bpm, frames=Math.round(beatsOf(s)*beat*sr);
  // Bound memory use for long forms. Include two bars before each chunk
  // so releases, ducking, compressor history and tempo echoes cross the seam.
  const chunk=Math.round(32*beat*sr);
  const lead=Math.round(Math.max(8,...tracks.flatMap(lane=>lane.notes.map(n=>n.d+4)))*beat*sr);
  const {data,view}=wavFile(frames,sr);
  for(let start=0;start<frames;start+=chunk){
    const count=Math.min(chunk,frames-start);
    const ctx=new OfflineAudioContext(2,lead+count,sr);
    const graph=bus(ctx,s);
    for(let pass=-Math.ceil(lead/frames);pass<=0;pass++){
      tracks.forEach(({notes},i)=>{
        const audible=solo===-1?!s.tracks[i].mute:i===solo;
        if(!audible&&i!==KICK)return;
        for(const n of notes){
          const at=pass*frames+Math.round(n.t*beat*sr)+lead-start;
          if(at<0||at>=lead+count)continue;
          if(i===KICK&&!s.tracks[KICK].mute)graph.duck(at/sr,s.pump??80);
          if(audible)graph.hit(i,n,at/sr,n.d*beat,s.tracks[i].patch);
        }
      });
    }
    const buffer=await ctx.startRendering();
    for(let c=0;c<2;c++){
      const samples=buffer.getChannelData(c);
      for(let j=0;j<count;j++){
        const value=Math.max(-1,Math.min(1,samples[j+lead]));
        view.setInt16(44+(start+j)*4+c*2,Math.round(32767*value),true);
      }
    }
  }
  return data;
}

function wavFile(frames,sr){
  const data=new Uint8Array(44+frames*4), view=new DataView(data.buffer);
  const str=(i,a)=>data.set(new TextEncoder().encode(a),i);
  const u32=(i,v)=>view.setUint32(i,v,true),u16=(i,v)=>view.setUint16(i,v,true);
  str(0,'RIFF'); u32(4,data.length-8); str(8,'WAVEfmt ');u32(16,16);u16(20,1);u16(22,2);
  u32(24,sr);u32(28,sr*4);u16(32,4);u16(34,16);str(36,'data');u32(40,frames*4);
  return {data,view};
}

// A single centered strike. Trim the compressor lookahead and leave peak headroom.
async function kickSample(s,patch){
  const sr=44100;
  const ctx=new OfflineAudioContext(2,sr,sr);
  const graph=bus(ctx,s);
  graph.channels[KICK].gain.value=1;
  graph.hit(KICK,{step:0,n:36,v:119,tone:.5},0,.25,patch);
  const audio=(await ctx.startRendering()).getChannelData(0);
  let first=0,end=audio.length,peak=0;
  while(first<end&&Math.abs(audio[first])<.00003)first++;
  while(end>first&&Math.abs(audio[end-1])<.00003)end--;
  for(let j=first;j<end;j++)peak=Math.max(peak,Math.abs(audio[j]));
  if(!peak)throw new Error('Empty kick render');
  first=Math.max(0,first-4);
  const {data,view}=wavFile(end-first,sr);
  for(let j=first;j<end;j++){
    const value=Math.round(audio[j]*29204/peak);
    const pos=44+(j-first)*4;
    view.setInt16(pos,value,true);
    view.setInt16(pos+2,value,true);
  }
  return {name:'Forma Kick '+patches[KICK][patch]+'.wav',bytes:data};
}
