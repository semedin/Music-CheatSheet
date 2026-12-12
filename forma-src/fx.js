// The sweep is performed on independent partials so that reversing the envelope
// also reverses the order in which the short-lived overtones bloom.
function transition(node,to,i,n,t,d,patch){
  const pitch=OT.hz(n.n),vel=n.v/110;
  const pan=node('StereoPanner',to);
  const rng=OT.rng(743+n.step*73+n.n);
  if(i===CANDY){
    // Each gesture is a miniature call and response, placed across the stereo field.
    const [ratio,decay,count,spacing,detune]=[
      [6,.012,3,.18,1.53],[2,.065,2,.48,2.81],[9,.008,5,.16,1.27],
      [1,.15,2,.73,3.01],[3,.024,4,.23,1.96],[4,.048,3,.33,1.43]
    ][patch];
    const side=rng()<.5?-1:1;
    for(let k=0;k<count;k++){
      const start=t+d*spacing*k+(k?rng()*.012:0);
      const spread=node('StereoPanner',to,{pan:side*(k%2?-.72:.65)});
      const f=pitch*ratio*(patch===2?.62+rng()*.68:1);
      for(const r of [1,detune]){
        const env=node('Gain',spread);
        const peak=vel*(r===1?.22:.11)*(.68**k);
        env.gain.setValueAtTime(0,start);
        env.gain.linearRampToValueAtTime(peak,start+.001);
        env.gain.exponentialRampToValueAtTime(.00001,start+decay*2);
        const hz=Math.min(12300,f*r);
        const osc=node('Oscillator',env,{frequency:hz});
        osc.frequency.setValueAtTime(hz*(patch===4?1.9:1.08),start);
        osc.frequency.exponentialRampToValueAtTime(hz,start+decay*.5);
        osc.start(start);osc.stop(start+decay*2);
      }
    }
    return;
  }
  const up=i===RISE;
  const ratios=(up?[
    [1,2.01,4.02],[1,1.5,2.004,4.01],[.5,1,2.99],[1,1.012,3.04],[1,2.007,3],[.5,1,2]
  ]:[
    [1,2,2.99],[1,2.71,4.12],[1,1.499,2.01],[1,2.02,3.99],[.5,1,1.5],[1,1.02,4.03]
  ])[patch];
  const curve=fn=>Float32Array.from({length:257},(_,j)=>fn(j/256));
  pan.pan.setValueCurveAtTime(curve(x=>(!up&&patch===4?0:.64)*Math.sin(x*Math.PI*(patch===4?4:1.5))),t,d);
  ratios.forEach((ratio,k)=>{
    const amp=node('Gain',pan);
    const freq=pitch*ratio;
    const osc=node('Oscillator',amp,{type:k===1&&patch!==1?'triangle':'sine'});
    osc.frequency.setValueCurveAtTime(curve(x=>Math.min(16000,freq*2**(fxBend(i,patch,x)/12))),t,d);
    amp.gain.setValueCurveAtTime(curve(x=>{
      const age=up?1-x:x;
      const shape=patch===1?Math.exp(-(4+3*k)*age):(1-age)**(1.3+.64*k);
      const pulse=up&&patch===2?.08+.92*Math.sin(Math.PI*(4*x+11*x*x))**6:
        !up&&patch===3?.17+.83*Math.exp(-5*(x*6%1)):1;
      const edge=Math.min(1,d*x*225,d*(1-x)*115);
      return vel*.165/(1+k*.65)*shape*pulse*edge;
    }),t,d);
    osc.start(t);osc.stop(t+d);
  });
}
