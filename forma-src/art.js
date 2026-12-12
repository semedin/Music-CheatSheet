function surface(canvas) {
  const scale=Math.min(2,window.devicePixelRatio || 1);
  const w=canvas.clientWidth,h=canvas.clientHeight;
  canvas.width=Math.round(w*scale);
  canvas.height=Math.round(h*scale);
  const c=canvas.getContext('2d');
  c.scale(scale,scale);
  return {c,w,h};
}

// Project an undulating surface as luminous scan lines. The cursor bends
// the two summits, so the pad itself responds to each gesture.
function landscape(canvas,x,y){
  const {c,w,h}=surface(canvas), rand=OT.rng(181);
  const grad=c.createLinearGradient(0,h*.72,w,h*.28);
  ['#eeff55','#b9ff51','#4fffb5','#31ebff','#629bff','#b07aff','#e99cff'].forEach((col,i)=>grad.addColorStop(i/6,col));
  c.fillStyle=grad;
  c.globalAlpha=.27;
  for(let u=0;u<19;u++)for(let v=0;v<19;v++)c.fillRect((u+.5)*w/19,(v+.5)*h/19,1,1);
  c.globalCompositeOperation='lighter';
  for(let j=0;j<1250;j++){
    const u=rand(), v=rand();
    c.globalAlpha=rand()**4*.62;
    c.fillRect(u*w,v*h,rand()*1.45+.35,1);
  }
  for(const [u,v] of [[.14,.6],[.51,.49],[.85,.42]]){
    const glow=c.createRadialGradient(w*u,h*v,0,w*u,h*v,w*.39);
    glow.addColorStop(0,['#97ff25','#14e2e8','#9955ff'][Math.round((u-.14)*3)]);
    glow.addColorStop(1,'transparent');
    c.globalAlpha=.16;c.fillStyle=glow;c.fillRect(0,0,w,h);
  }
  c.strokeStyle=grad;c.fillStyle=grad;
  const {sin,cos,exp}=Math;
  for(let j=0;j<116;j++){
    const z=j/115;
    c.beginPath();
    for(let i=0;i<=300;i++){
      const u=i/300;
      const ridge=(a,b)=>exp(-((u-a)**2)/b);
      const left=ridge(.18+.21*z,.015)*(.28+.1*y)*sin(2.9*z+.28);
      const right=ridge(.65+.26*z,.018)*(.29+.15*x)*cos(3*z-.32);
      const wave=.065*sin(11*u+z*6+x*2)+.036*sin(17*u-z*5+y)+.015*sin(23*u+z*7);
      const v=.09+.82*(.46+.30*z+wave-left-right+.09*sin(u*6+z*5));
      c.lineTo(u*w,v*h);
      if(rand()<.067){
        c.globalAlpha=rand()*.63;
        c.fillRect(u*w,v*h+rand()**2*24-12,1,1);
      }
    }
    c.globalAlpha=.15+.41*(.5+.5*cos(z*12))**2;
    c.lineWidth=.72;
    c.stroke();
  }
  if(state.drift){
    c.globalAlpha=.68;c.strokeStyle='#fff';c.setLineDash([3,5]);
    c.beginPath();c.ellipse(x*w,(1-y)*h,w*Math.min(.24,x,1-x),h*Math.min(.24,y,1-y),0,0,Math.PI*2);c.stroke();
  }
}

function waveform(canvas,tracks,progress,beats){
  const {c,w,h}=surface(canvas);
  const bins=Math.floor(w/3.2);
  const energy=new Float32Array(bins);
  tracks.forEach(({notes},i)=>{
    if(state.tracks[i].mute)return;
    for(const n of notes){
      const start=Math.floor(n.t*bins/beats);
      for(let j=start;j<bins;j++){
        const age=(j-start)*beats/bins;
        if(age>n.d+.5) break;
        energy[j]+=n.v/127*Math.exp(-age/(.048+n.d*.44))*[.21,.56,.67,.47,.29,1.35,.27,.39,.2][i];
      }
    }
  });
  const rand=OT.rng(288);
  for(let j=0;j<bins;j++){
    const height=2+(h-2)*Math.min(1,Math.sqrt(energy[j]/2.6))*(.55+.45*rand());
    c.fillStyle=j/bins<=progress?'#c0fa68':'#848490';
    c.fillRect(j*w/bins,(h-height)/2,1.8,height);
  }
}
