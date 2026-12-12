
/* MIDI + zip export (store-only zip, format-1 MIDI, 96 ticks per quarter) */
const MX=(()=>{const enc=new TextEncoder(),str=s=>[...enc.encode(s)];
 const vlq=n=>{n=Math.max(0,Math.round(n));const b=[n&127];while(n>>=7)b.unshift((n&127)|128);return b};
 const u32=n=>[n>>>24&255,n>>>16&255,n>>>8&255,n&255],u16=n=>[n>>8&255,n&255];
 function track(name,notes,meta){const ev=[{t:0,o:-2,b:[0xFF,0x03,...vlq(str(name).length),...str(name)]}];
  (meta||[]).forEach(m=>{const s=str(m.text);ev.push({t:Math.max(0,Math.round(m.t)),o:-1,b:[0xFF,0x05,...vlq(s.length),...s]})});
  notes.forEach(x=>{const t=Math.max(0,Math.round(x.t)),d=Math.max(1,Math.round(x.d)),ch=x.ch||0,v=Math.max(1,Math.min(127,Math.round(x.v)));ev.push({t,o:1,b:[0x90|ch,x.n,v]});ev.push({t:t+d,o:0,b:[0x80|ch,x.n,0]})});
  ev.sort((a,b)=>a.t-b.t||a.o-b.o);let last=0;const data=[];ev.forEach(e=>{data.push(...vlq(e.t-last),...e.b);last=e.t});data.push(0,0xFF,0x2F,0);
  return [0x4D,0x54,0x72,0x6B,...u32(data.length),...data]}
 function file(bpm,tracks){const tp=Math.round(60000000/bpm);const t0=[0,0xFF,0x51,3,tp>>16&255,tp>>8&255,tp&255,0,0xFF,0x58,4,4,2,24,8,0,0xFF,0x2F,0];
  let out=[0x4D,0x54,0x68,0x64,0,0,0,6,0,1,...u16(tracks.length+1),...u16(96),0x4D,0x54,0x72,0x6B,...u32(t0.length),...t0];tracks.forEach(t=>{out=out.concat(t)});return new Uint8Array(out)}
 const CT=(()=>{const t=new Uint32Array(256);for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;t[n]=c>>>0}return t})();
 const crc=b=>{let c=0xFFFFFFFF;for(let i=0;i<b.length;i++)c=CT[(c^b[i])&255]^(c>>>8);return (c^0xFFFFFFFF)>>>0};
 function zip(files){const l16=n=>[n&255,n>>8&255],l32=n=>[n&255,n>>>8&255,n>>>16&255,n>>>24&255];const parts=[];let cen=[],off=0;
  files.forEach(f=>{const nm=str(f.name),c=crc(f.data),sz=f.data.length;
   const h=[0x50,0x4b,3,4,...l16(20),0,0,0,0,0,0,...l16(0x21),...l32(c),...l32(sz),...l32(sz),...l16(nm.length),0,0,...nm];parts.push(new Uint8Array(h),f.data);
   cen=cen.concat([0x50,0x4b,1,2,...l16(20),...l16(20),0,0,0,0,0,0,...l16(0x21),...l32(c),...l32(sz),...l32(sz),...l16(nm.length),0,0,0,0,0,0,0,0,0,0,0,0,...l32(off),...nm]);off+=h.length+sz});
  const cd=new Uint8Array(cen);parts.push(cd,new Uint8Array([0x50,0x4b,5,6,0,0,0,0,...l16(files.length),...l16(files.length),...l32(cd.length),...l32(off),0,0]));return new Blob(parts,{type:'application/zip'})}
 const dlP=(window.claude&&window.claude.use)?window.claude.use('downloads').catch(()=>null):Promise.resolve(null);
 const slug=s=>s.toLowerCase().replace(/[^a-z0-9äöå]+/g,'-').replace(/^-|-$/g,'');
 async function save(name,files,say){const dl=await dlP;if(!dl){const a=document.createElement('a'),u=URL.createObjectURL(zip(files));a.href=u;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000);say('Saved '+name+'. Unzip it and drag the .mid files into Ableton.');return}
  try{await dl.save({filename:name,data:zip(files)});say('Saved '+name+'. Unzip it and drag the .mid files into Ableton.')}
  catch(e){say(e&&e.code==='declined'?'Export cancelled.':'Could not save: '+(e&&e.message||'unavailable'))}}
 return {track,file,save,slug}})();
