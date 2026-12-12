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
    },channels[KICK],time,.69*vel);
  }
  // Tail pitch, length, pitch envelope, drive, beater, shell overtone.
  const kicks=[
    [43,.32,75,25,2.1,.54,.21], [38,.78,48,42,1.3,.14,.08],
    [58,.18,108,39,1.9,.85,.31], [49,.26,83,21,2.6,.97,.45],
    [54,.23,42,25,1.12,.08,.23], [40,.39,61,17,1.72,.35,.17],
    [46,.31,98,31,3.8,.73,.47], [55,.215,85,32,1.52,.47,.12],
    [42,.48,66,21,1.93,.36,.25]
  ];
  function designedKick(patch,time,vel){
    const [f,len,sweep,speed,drive,click,ring]=kicks[patch-7];
    sample('shell'+patch,len,()=>{
      const rng=OT.rng(107+patch);
      let phase=0,lp=0;
      return u=>{
        phase+=tau/sr*(f+sweep*exp(-u*speed)+click*315*exp(-u*280));
        const grit=(rng()*2-1)*click;
        lp+=.52*(grit-lp);
        const edge=(lp+.43*sin(phase*5.7))*exp(-u*247)*click;
        const shell=sin(phase)+ring*sin(phase*2.013)*exp(-u*14);
        const air=patch===15?.24*sin(phase*1.49)*sin(PI*u/len)**2:0;
        const decay=exp(-(patch===8?2.45:1.55)*u/len)*Math.min(1,(len-u)/(.23*len))**2;
        return (.88*tanh(drive*(shell+edge))+air)*decay;
      };
    },channels[KICK],time,.82*vel);
  }
  function kit(n,t,patch,vel){
    const wood=patch===8,tape=patch===9,rim=n.n===37,clap=n.n===38;
    const length=rim?.09:clap?.22:n.n===46?.18:.057;
    const pan=rim?-.3:clap?0:.34*sin(n.step);
    const dest=node('StereoPanner',drumBus,{pan});
    const hp=node('BiquadFilter',dest,{type:'highpass',frequency:clap?130:rim?330:wood?3000:tape?4200:6700});
    const variation=n.step%5;
    sample(['kit',patch,n.n,variation].join('/'),length,()=>{
      const rng=OT.rng(972+variation);
      let z=0;
      return u=>{
        const w=rng()*2-1;
        z+=(tape?.19:.54)*(w-z);
        const f=tau*u*(wood?530:tape?350:760);
        const ring=sin(f)+.53*sin(f*(wood?1.67:2.41));
        if(rim)return (.58*ring+.32*w)*exp(-u*(wood?43:77));
        if(clap){
          const slap=u<.025?exp(-370*(u%.008)):0;
          return (.78*z+.29*sin(f*.42))*exp(-u*19)+.57*w*slap;
        }
        const glint=sin(13*f)*sin(4.27*f);
        return (wood?.63*ring+z:tape?1.6*z:.53*w+.37*glint)*exp(-u*4/length);
      };
    },hp,t,vel*(clap?.27:rim?.21:.28));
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
        if(patch===10)body=tanh((1+grit*4)*(sin(phase*2)+.55*sin(phase*3+edge*2)));
        if(patch===11)body=sin((2.3+grit*3+edge)*pure)*.72;
        if(patch===12)body=tanh((.7+grit*2)*sin(phase*2+sin(phase*3)*(.32+edge*3)));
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
    if(i===KICK){
      if(patch>=7)designedKick(patch,t,vel);
      else kick(patch===6,t,vel);
    }else if(i===3){
      if(patch>=7)kit(n,t,patch,vel);
      else metal(n,t,vel,patch===6);
    }else if(i===2)weight(n,t,d,patch,drive);
    else haze(i,n,t,d,patch,vel);
  }
  return {hit,duck};
}
