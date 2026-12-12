import numpy as np, wave, json, sys
f=wave.open(sys.argv[1]); SR=f.getframerate(); x=np.frombuffer(f.readframes(f.getnframes()),np.int16)/32768.0
hop=256; win=1024; n=(len(x)-win)//hop
frames=np.stack([x[i*hop:i*hop+win]*np.hanning(win) for i in range(n)])
S=np.abs(np.fft.rfft(frames,axis=1)); freqs=np.fft.rfftfreq(win,1/SR)
low=S[:,(freqs>25)&(freqs<60)].sum(1)
flux=np.maximum(0,np.diff(low,prepend=low[0])); fr=SR/hop
# tempo by autocorrelation in 70..180 BPM
ac=np.correlate(flux-flux.mean(),flux-flux.mean(),'full')[len(flux)-1:]
lags=np.arange(len(ac)); bpm_l=60*fr/np.maximum(lags,1); m=(bpm_l>70)&(bpm_l<180)
lag=lags[m][np.argmax(ac[m])]
# refine with parabolic interp
a,b,c=ac[lag-1],ac[lag],ac[lag+1]; lag_r=lag+0.5*(a-c)/(a-2*b+c); period=lag_r/fr; bpm=60/period
# kick onsets: peaks of flux above threshold
th=flux.max()*0.4; cand=[i for i in range(1,len(flux)-1) if flux[i]>th and flux[i]>=flux[i-1] and flux[i]>flux[i+1]]
pk=[]
for i in sorted(cand,key=lambda i:-flux[i]):
    if all(abs(i-j)>0.35*fr for j in pk): pk.append(i)
pk.sort()
# refine each onset to sample-accurate max of |x| lowpassed within +-15ms, take attack start = where envelope crosses 50% of local peak
onsets=[]
for i in pk:
    c=i*hop+win//2; s=max(0,c-int(.03*SR)); e=c+int(.03*SR); seg=np.abs(x[s:e]); 
    k=np.argmax(seg>0.5*seg.max()); onsets.append((s+k)/SR)
onsets=np.array(onsets)
# fit grid phase: t = phase + k*period (least squares on kick onsets)
k=np.round((onsets-onsets[0])/period); A=np.vstack([np.ones_like(k),k]).T
phase,per=np.linalg.lstsq(A,onsets,rcond=None)[0]
for _ in range(3):  # robust refit: drop onsets more than 40ms off the grid
    k=np.round((onsets-phase)/per); r=np.abs(onsets-(phase+k*per)); keep=r<0.04
    phase,per=np.linalg.lstsq(np.vstack([np.ones(keep.sum()),k[keep]]).T,onsets[keep],rcond=None)[0]
rejected=onsets[~keep].tolist(); onsets=onsets[keep]; k=k[keep]
dev=float(np.max(np.abs(onsets-(phase+k*per))))
phase=phase-np.floor(phase/per+1e-9)*per
bar=4*per; nb=int(len(x)/SR/bar)
rms=[float(np.sqrt(np.mean(x[int((phase+i*bar)*SR):int((phase+(i+1)*bar)*SR)]**2))) for i in range(nb)]
jump=np.diff(rms); drop_bar=int(np.argmax(jump))+1; drop_t=phase+drop_bar*bar
res=dict(bpm=round(float(60/per),3),bpm_autocorr=round(float(bpm),2),beat=float(per),phase=float(phase),
 first_kick=float(onsets[0]),kicks=len(onsets),max_kick_dev_ms=round(dev*1000,2),rejected=[round(v,3) for v in rejected],
 energy_per_bar=[round(r,4) for r in rms],drop_bar=drop_bar+1,drop_t=round(float(drop_t),4))
json.dump(res,open(sys.argv[2],'w'),indent=1); print(json.dumps(res,indent=1))
