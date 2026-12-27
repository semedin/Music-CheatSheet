"""python3 eramaa_check.py PACKDIR [--keys]: exact lengths, format, peaks, clicks at the ends, loop seams, late attacks, risers that do not rise, near-duplicates."""
import sys, os; D=sys.argv[1]; K='--keys' in sys.argv; sys.argv=['x',D]+['--keys']*K
import numpy as np, wave, struct
import eramaa_build as b; from sheet import rd; from multiprocessing import Pool; from scipy.signal import butter, sosfilt
def one(j):
    j=b.SHIP[j]
    p=os.path.join(D,j['path']); r=j['r']; k=r['kind']; w=wave.open(p); x=rd(p); e=[]; n=j['b'] or r.get('beats'); m=x.mean(1)
    if (w.getframerate(),w.getsampwidth(),w.getnchannels())!=(44100,3,2): e.append('format')
    if 'bpm' in r and abs(len(x)-n*60/r['bpm']*44100)>1: e.append(f'length {len(x)} want {n*60/r["bpm"]*44100:.0f}')
    pk=np.abs(x).max(); 
    if not .7<pk<.9: e.append(f'peak {pk:.2f}')
    if k!='loop' and np.abs(x[-1]).max()>.002: e.append(f'end click {np.abs(x[-1]).max():.3f}')
    if k=='loop':
        q=np.abs(np.diff(np.concatenate([x[-300:],x[:300]]),2,axis=0)).max(1); ref=np.abs(np.diff(x,2,axis=0)).max()
        if q[296:301].max()>.5*ref: e.append('seam %.2f'%(q[296:301].max()/ref))
    if k in('shot','from'):
        env=np.abs(m); a=np.argmax(env>.25*env.max())/44.1
        if r['cat'][:2] in('09','10','12','03','05') and a>8: e.append(f'late {a:.0f}ms')
    if r['cat'][:2] in ('01','02'):
        L=len(x); a=np.sqrt((x[:L//4]**2).mean()); z=np.sqrt((x[L//2:L*9//10]**2).mean())
        if z<1.5*a: e.append(f'flat rise {z/a:.2f}')
    dc=abs(x.mean()); 
    if dc>.004: e.append(f'dc {dc:.3f}')
    # abrupt stop: loss of >25 dB in 10 ms above -50 dB outside loops
    if k=='shot':
        s=10*np.log10((m[:len(m)//441*441].reshape(-1,441)**2).mean(1)+1e-12); d=s[2:]-s[:-2]; i=np.argmin(d)
        if len(s)>20 and d[i]<-28 and s[i]>-45 and r['name'] not in(): e.append(f'drop {d[i]:.0f}dB@{i*.01:.2f}s')
    P=np.abs(np.fft.rfft(m[:44100],65536))**2; f=np.geomspace(3,32000,60).astype(int); v=np.log10(np.add.reduceat(P,np.unique(f))+1e-9); ev=np.array([np.sqrt((c**2).mean()) for c in np.array_split(x[:88200],40)])
    return j['path'],e,np.concatenate([(v-v.mean())/v.std()/len(v)**.5,(ev-ev.mean())/ev.std()/40**.5])/2**.5,r['name']
if __name__=='__main__':
    R=Pool(4).map(one,range(len(b.SHIP)),4); bad=[(a,e) for a,e,*_ in R if e]
    for z in bad: print(*z)
    if not K:
        V=np.array([r[2] for r in R]); C=V@V.T
        for i,j in zip(*np.where(np.triu(C,1)>.98)):
            if R[i][3]!=R[j][3]: print('similar',R[i][3],R[j][3],round(C[i,j],3))
    print(len(R),'files',len(bad),'flagged')
