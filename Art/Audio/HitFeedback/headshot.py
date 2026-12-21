"""Render a short metallic confirmation cue, with 32 ms clearance for the shot transient."""
from math import exp, sin, tau
from pathlib import Path
import wave, array, random
rate=48000
rng=random.Random(751)
samples=[]
for i in range(int(.36*rate)):
    t=i/rate-.032
    x=0
    if t>0:
        x=rng.uniform(-.38,.38)*exp(-t/.003)
        for delay,freq,amp,fall in [(0,1230,.59,.036),(0,2870,.22,.026),(0,4680,.17,.012),(.017,1845,.66,.063),(.017,3660,.16,.041),(.017,2410,.11,.029)]:
            u=t-delay
            if u>0:
                x+=amp*sin(tau*freq*u)*(1-exp(-u/.0014))*exp(-u/fall)
    samples.append(x*min(1,(.328-t)/.032))
gain=27000/max(map(abs,samples))
with wave.open(str(Path(__file__).with_name('SW_Headshot.wav')),'wb') as out:
    out.setparams((1,2,rate,0,'NONE','NONE'))
    out.writeframes(array.array('h',(round(x*gain) for x in samples)).tobytes())
