// Procedural percussion and bass. Render short mono buffers on demand so the
// kick's phase, distortion, and transient stay identical across preview and WAV.
function technoRack(ctx,node,channels,bpm,room){
  const sr=ctx.sampleRate, beat=60/bpm;
  const {sin,cos,exp,tanh,PI}=Math, tau=2*PI;
  const cache=new Map();
  const drumBus=channels[3];
  const bass=node('Gain',channels[2]);
  const cloud=node('Gain',room,{gain:1.04});
  const echo=node('Delay',cloud,{delayTime:beat*.75});
  const rolloff=node('BiquadFilter',echo,{frequency:1640});
  const echoIn=node('BiquadFilter',rolloff,{type:'highpass',frequency:260});
  echo.connect(node('Gain',echoIn,{gain:.52}));
  const texture=[0,1,4].map(i=>{
    const bus=node('BiquadFilter',channels[i],{type:'highpass',frequency:i===1?138:235});
    bus.connect(node('Gain',echoIn,{gain:i===0?2.3:1.15}));
    return bus;
  });
  const fade=(t,len)=>Math.min(1,t*2800,(len-t)*350);
  function sample(key,len,build,to,t,level){
    if(!cache.has(key)){
      const buffer=ctx.createBuffer(1,Math.ceil(len*sr),sr);
      const data=buffer.getChannelData(0);
      const fn=build();
      for(let j=0;j<data.length;j++)data[j]=fn(j/sr)*fade(j/sr,len);
      if(cache.size>=80)cache.delete(cache.keys().next().value);
      cache.set(key,buffer);
    }
    const source=node('BufferSource',node('Gain',to,{gain:level}),{buffer:cache.get(key)});
    source.start(t);
  }
  function kick(carbon,time,vel){
    const len=Math.min(.295,beat*.61);
    sample('kick'+carbon,len,()=>{
      const rng=OT.rng(734), f=carbon?48:44;
      let phase=0,prev=0;
      return t=>{
        // Fast beater, slower descending membrane, stable tail.
        phase+=tau/sr*(f+187*exp(-t*225)+58*exp(-t*22)+11*exp(-t*11));
        const white=rng()-.5;
        const beater=(white-prev*.79)*exp(-t*342);
        prev=white;
        const core=sin(phase)+.29*sin(2*phase+.3)*exp(-t*17);
        const drive=(carbon?1.52:1.27)+1.55*exp(-t*31);
        const env=exp(-2.2*t)*Math.min(1,(len-t)/(.28*len))**2;
        return env*tanh(drive*core+1.6*beater);
      };
    },drumBus,time,.69*vel);
  }
  function metal(n,t,vel,carbon){
    const open=n.n===46,clap=n.n===38,rim=n.n===37;
    const variant=(n.step*7+Math.floor(n.step/4))%5;
    const len=clap?.19:rim?.109:open?.203:.069;
    const dest=node('StereoPanner',drumBus,{pan:clap?.04:rim?-.31:open?.32:variant*.18-.42});
    const hp=node('BiquadFilter',dest,{type:'highpass',frequency:clap?840:rim?330:carbon?6350:5300,Q:.63});
    const lp=node('BiquadFilter',hp,{frequency:clap?7200:rim?2650:12600});
    sample([n.n,variant,carbon].join('/'),len,()=>{
      const rng=OT.rng(715+variant);
      let slow=0;
      return u=>{
        const w=rng()*2-1;
        slow+=.24*(w-slow);
        if(clap){
          const flam=u<.026?exp(-220*(u%.009)):0;
          return (w*.63+slow)*(.76*flam+.59*exp(-u*21));
        }
        if(rim){
          const body=sin(tau*391*u)+.73*sin(tau*723*u)+.35*sin(tau*1227*u);
          return (.42*body*exp(-u*61)+w*exp(-u*114))*1.3;
        }
        const ring=sin(tau*3451*u)*sin(tau*(5267+variant*17)*u)+
          .6*sin(tau*6370*u)*sin(tau*4189*u);
        return (w+.24*ring)*(.78*exp(-u*(open?20:70))+.32*exp(-u*510));
      };
    },lp,t,vel*(clap?.4:rim?.29:open?.32:.35));
  }
  function weight(n,t,d,patch,drive){
    const deep=patch===8, roller=patch===9;
    const freq=OT.hz(n.n), vel=n.v/110;
    const tone=Math.round(n.tone*16)/16;
    const gate=Math.round(d*1000)/1000, len=gate+.021;
    const key=[patch,n.n,gate,tone,drive].join('/');
    sample(key,len,()=>{
      let phase=0,lp=0,lp2=0,rumble=0;
      const rng=OT.rng(73);
      const grit=drive/100;
      const rise=deep?.047:roller?.006:.012;
      const cut=deep?495:roller?950:720;
      const reflections=new Float32Array(Math.round(.038*sr));
      let idx=0;
      return u=>{
        phase+=tau*freq*(1+.026*exp(-u*72))/sr;
        const pure=sin(phase);
        const attack=1-exp(-u/rise);
        const release=Math.min(1,(len-u)/.022);
        // Keep sub clean while driving the upper partials. No stereo detune below 100 Hz.
        const edge=exp(-u*(roller?26:14));
        const upper=.53*sin(phase*2+.32)+.41*sin(phase*3+.4)+
          (.19+.41*edge)*sin(phase*4)+.17*sin(phase*5)+.1*sin(phase*7);
        let body=tanh((.68+grit*3.4)*upper);
        if(deep){
          // Short damped reflections, with a noisy excitation for the room tail.
          rumble+=.19*(reflections[idx]-rumble);
          reflections[idx]=body*.55+rumble*.43+(rng()-.5)*.8;
          idx=(idx+1)%reflections.length;
          body=.64*body+.69*rumble;
        }
        const hz=cut*(.48+tone)*(.67+edge*2);
        const alpha=1-exp(-tau*hz/sr);
        lp+=alpha*(body-lp);
        lp2+=alpha*(lp-lp2);
        const env=attack*release*(roller?.78+.22*edge:1);
        return env*(.54*pure+(.15+.34*grit)*lp2);
      };
    },bass,t,vel);
  }
  function haze(i,n,t,d,patch,vel){
    const mist=i===4, chord=i===0, oxide=i===1&&patch===6;
    const bus=texture[chord?0:mist?2:1];
    const f=OT.hz(n.n);
    const motion=.5+.5*cos(tau*(n.step/64+.18));
    const tone=.5+n.tone;
    const hold=Math.min(d,mist?.46:chord?.135:oxide?.325:.107);
    const tail=mist?.41:chord?.28:oxide?.35:.088;
    for(const sign of [-1,1]){
      const pan=node('StereoPanner',bus,{pan:sign*(mist?.91:chord?.77:.51)});
      const start=t+(sign===1?.008:0);
      const amp=node('Gain',pan);
      const peak=vel*(mist?.31:chord?.055:oxide?.091:.105);
      const a=amp.gain;
      a.setValueAtTime(0,start);
      a.linearRampToValueAtTime(peak,start+Math.min(hold*.65,mist?.054:chord?.015:.004));
      a.exponentialRampToValueAtTime(peak*(mist?.48:.31),start+hold);
      a.exponentialRampToValueAtTime(.00001,start+hold+tail);
      const lp=node('BiquadFilter',amp,{frequency:600,Q:mist?3:chord?1.65:2.15});
      const cutoff=(mist?4200:chord?2100:oxide?1860:1670)*tone*(.55+motion*.95)*vel;
      lp.frequency.setValueAtTime(cutoff,start);
      lp.frequency.exponentialRampToValueAtTime(mist?810:chord?410:240,start+hold+.045);
      if(mist){
        // Noise articulated by moving resonances, without an exposed vowel oscillator.
        const key='air'+(n.step%3)+sign;
        if(!cache.has(key)){
          const noise=ctx.createBuffer(1,sr,sr), data=noise.getChannelData(0), rng=OT.rng(70+n.step%3+sign);
          for(let j=0;j<sr;j++)data[j]=rng()*2-1;
          cache.set(key,noise);
        }
        const noise=cache.get(key);
        const band=node('BiquadFilter',lp,{type:'bandpass',frequency:f*3.6,Q:2});
        band.frequency.exponentialRampToValueAtTime(f*6,start+hold);
        const src=node('BufferSource',band,{buffer:noise});
        src.start(start);src.stop(start+hold+tail);
      }
      const osc=node('Oscillator',mist?node('Gain',lp,{gain:.074}):lp,
        {type:chord||oxide||mist?'sawtooth':'square',frequency:f*(1+sign*(mist?.009:.004))});
      osc.start(start);osc.stop(start+hold+tail);
    }
  }
  function duck(t,depth){
    const a=bass.gain;
    a.cancelScheduledValues(t);
    a.setValueAtTime(1,t);
    a.linearRampToValueAtTime(1-depth*.0098,t+.003);
    a.setValueAtTime(1-depth*.0098,t+beat*.19);
    a.linearRampToValueAtTime(1,t+beat*.54);
  }
  function hit(i,n,t,d,patch,drive){
    const vel=n.v/110;
    if(i===3){
      if(n.n===36)kick(patch===6,t,vel);
      else metal(n,t,vel,patch===6);
    }else if(i===2)weight(n,t,d,patch,drive);
    else haze(i,n,t,d,patch,vel);
  }
  return {hit,duck};
}
