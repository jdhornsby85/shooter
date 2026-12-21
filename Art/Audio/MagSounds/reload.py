"""Generate the original magazine Foley layers in 48 kHz mono PCM."""
from math import sin,exp,tau,tanh
import wave,array,random
from pathlib import Path
rng=random.Random(715)
sr=48000
def sound(name,duration,impacts,scrape):
    samples=[0.]*round(sr*duration)
    for at,a,f in impacts:
        lp=0
        for i in range(round(sr*at),len(samples)):
            t=i/sr-at
            v=rng.uniform(-1,1)
            lp+=.31*(v-lp)
            x=lp*exp(-t/.011)*1.5+(v-lp)*exp(-t/.003)*.54
            for ratio,amp,fall in [(1,.42,.014),(1.73,.22,.022),(4.71,.12,.013),(6.14,.085,.028)]:
                x+=sin(tau*f*ratio*t)*amp*exp(-t/fall)
            samples[i]+=x*a
    start,length,level=scrape
    low=high=0
    for j in range(int(sr*length)):
        t=j/sr
        v=rng.uniform(-1,1)
        high+=.55*(v-high)
        low+=.07*(v-low)
        samples[int(sr*start)+j]+=(high-low)*level*sin(tau*.5*t/length)**.7*(.76+.24*sin(tau*(93*t+128*t*t)))
    data=[tanh(x) for x in samples]
    gain=25300/max(map(abs,data))
    with wave.open(str(Path(__file__).with_name('SW_Mag'+name+'.wav')),'wb') as w:
        w.setparams((1,2,sr,0,'NONE','NONE'))
        w.writeframes(array.array('h',(round(gain*x) for x in data)).tobytes())
sound('Release',.34,[(0,.8,920),(.014,.57,593),(.053,1,355),(.065,.32,1900),(.177,.28,475)],(.047,.21,.26))
sound('Insert',.23,[(0,.38,370),(.025,.17,830),(.054,.12,640),(.137,.42,270)],(.002,.16,.37))
sound('Seat',.24,[(0,1,151),(.005,.91,335),(.021,.47,960),(.038,.33,623),(.076,.14,1483)],(.002,.08,.16))
