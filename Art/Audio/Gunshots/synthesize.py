"""Original Slate and Mk II game sound effects. Python 3, no dependencies."""
import math, random, wave, array
from pathlib import Path
from math import exp, sin, tau, tanh
SR=48000
OUT=Path(__file__).resolve().parent
def seconds(t):return round(SR*t)
def shot(pistol):
    rng=random.Random(881 if pistol else 452)
    n=seconds(1.04 if pistol else .68)
    dry=[0.0]*n
    def burst(buf,at,level,lo,hi,decay,rise=.00025):
        # Two independent cutoffs for each burst of filtered noise.
        a,b=[1-exp(-tau*f/SR) for f in (lo,hi)]
        l=h=0
        for j in range(seconds(at),min(n,seconds(at+decay*9))):
            t=(j-seconds(at))/SR
            v=rng.uniform(-1,1)
            h+=b*(v-h)
            l+=a*(h-l)
            buf[j]+=level*(h-l)*exp(-t/decay)*(1-exp(-t/rise))
    def tone(at,gain,freq,sweep,rate,decay):
        for j in range(seconds(at),min(n,seconds(at+decay*8))):
            t=(j-seconds(at))/SR
            dry[j]+=gain*sin(tau*(freq*t+sweep*rate*(1-exp(-t/rate))))*exp(-t/decay)*(1-exp(-t/.0004))
    burst(dry,0,2.9,950,14600,.006)
    burst(dry,.001,2.6,190,4600,.024 if pistol else .015)
    burst(dry,.004,3.7,65,640,.051 if pistol else .032)
    burst(dry,.011,1.7,160,2600,.044 if pistol else .028)
    tone(.0005,1.28,71 if pistol else 105,235,.006,.046 if pistol else .029)
    tone(.002,.63,119 if pistol else 174,340,.003,.026)
    tone(.004,.36,51 if pistol else 82,62,.012,.061 if pistol else .033)
    # Action clack and short steel resonances.
    for at,amp in [(.017,.71),(.071 if pistol else .052,.52),(.078 if pistol else .056,.31)]:
        burst(dry,at,amp,680,10400,.003)
        for f in ([710,1850,3060] if pistol else [1120,2440,4110]):
            tone(at,.081*amp,f,20,.003,.014)
    dry=[tanh(x*1.3) for x in dry]
    channels=[]
    for side in [-1,1]:
        wet=[0.]*n
        for delay,gain in [(.028,.16),(.047,.12),(.088,.095),(.136,.054),(.193,.034)]:
            d=seconds(delay*(1 if pistol else .68)+side*rng.uniform(-.004,.004))
            v=0
            for j in range(d,n):
                v+=.28*(dry[j-d]-v)
                wet[j]+=gain*v
        burst(wet,.027,.78 if pistol else .42,85,1500,.142 if pistol else .09,.032)
        burst(wet,.048,.21 if pistol else .13,390,4700,.127 if pistol else .076,.021)
        ch=[];dc=0
        for i,x in enumerate(dry):
            v=x+wet[i]
            dc+=.004*(v-dc)
            ch.append((v-dc)*min(1,(n-1-i)/1000))
        channels.append(ch)
    peak=max(abs(x) for ch in channels for x in ch)
    data=array.array('h',(round(v*26000/peak) for pair in zip(*channels) for v in pair))
    name='SW_SlateShot' if pistol else 'SW_MkIIShot'
    with wave.open(str(OUT/(name+'.wav')),'wb') as w:
        w.setparams((2,2,SR,0,'NONE','NONE'));w.writeframes(data.tobytes())
    print(name,n/SR,max(data),min(data))
if __name__=='__main__':
    shot(True)
    shot(False)
