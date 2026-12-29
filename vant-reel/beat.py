"""Original 120 bpm beat for the reel, synthesised from scratch (no samples, no licences)."""
import numpy as np, sys
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
R=48000;N=16*R;rng=np.random.default_rng(7);L=np.zeros(N);Rr=np.zeros(N);mus=np.zeros(N)
def tt(d):return np.arange(int(d*R))/R
def f(x,a,k):return sosfilt(butter(2,a,k,fs=R,output='sos'),x)
def add(x,at,g=1,pan=0,duck=False):
    i=int(at*R)
    if i<0:x=x[-i:];i=0
    x=x[:N-i]*g
    if duck:mus[i:i+len(x)]+=x
    else:L[i:i+len(x)]+=x*(1-max(0,pan));Rr[i:i+len(x)]+=x*(1+min(0,pan))
def kick():t=tt(.42);return np.sin(2*np.pi*(46*t+22*(1-np.exp(-t*28))/ (28/6)))*np.exp(-t*8)+.25*f(rng.normal(size=len(t)),3000,'high')*np.exp(-t*300)
def clap():
    t=tt(.25);n=f(rng.normal(size=len(t)),[900,5200],'band');e=np.exp(-t*20)
    for d in(.0,.011,.022):e+=np.where(t>=d,np.exp(-(t-d)*170),0)
    return n*e*.8
def hat(o=0):t=tt(.2 if o else .05);return f(rng.normal(size=len(t)),7500,'high')*np.exp(-t*(18 if o else 75))
def bass(fr,d):t=tt(d);return np.tanh(2.2*np.sin(2*np.pi*fr*t)*np.minimum(1,t*200))*np.exp(-t*1.6)*np.minimum(1,(d-t)*60)
def whoosh(d,peak=.75):
    t=tt(d);n=rng.normal(size=len(t));p=t/d;e=np.where(p<peak,(p/peak)**3,((1-p)/(1-peak))**2)
    return (f(n,[300,1800],'band')*(1-p)+f(n,[1500,8000],'band')*p)*e
def boom():t=tt(1.8);return np.sin(2*np.pi*(34*t+3*(1-np.exp(-t*9))))*np.exp(-t*2.4)+.3*f(rng.normal(size=len(t)),500,'low')*np.exp(-t*6)
def pad(fs,d):
    t=tt(d);x=sum(np.sin(2*np.pi*q*k*t*(1+e)+k)/k**1.6 for q in fs for k in(1,2,3,4) for e in(-.002,.002));return x*np.minimum(1,t*3)*np.minimum(1,(d-t)*4)
A=55.0;n=lambda s:A*2**(s/12)
add(pad([n(0),n(12),n(15),n(19)],2),0,.035,duck=True)
for i,ch in enumerate([(0,12,15,19),(-4,8,12,15),(0,12,15,19),(-4,8,12,15),(-2,10,14,17),(0,12,15,19)]):
    add(pad([n(c) for c in ch],2.05),2+2*i,.03,duck=True)
    r=n(ch[0]);[add(bass(r,d),2+2*i+o,.34,duck=True) for o,d in((0,.7),(.75,.45),(1.25,.3),(1.5,.45))]
    base=2+2*i
    for o in(0,.75,1.25) if i%2 else(0,.75,1):add(kick(),base+o,.8)
    for o in(.5,1.5):add(clap(),base+o,.33)
    for j in range(16):add(hat(),base+j*.125,.13*(1 if j%2==0 else .55),pan=.3*(-1)**j)
    add(hat(1),base+1.75,.1)
    if i in(2,5):[add(hat(),base+1.75+j/24,.1+.01*j) for j in range(6)]
for b in(.35,.45,1.0):add(kick(),b,.16)
add(whoosh(1.9,.97),.1,.5);add(whoosh(1.0,.97),13,.4)
for x in(5,7,9,11):add(whoosh(.5,.5),x-.25,.5,pan=.2)
for x in(4,6,8,10):add(whoosh(.4,.6),x-.22,.32,pan=-.3)
add(boom(),2,.75);add(boom(),12,.45);add(boom(),14,.95);add(clap(),14,.3)
add(pad([n(0),n(12),n(19),n(24)],2),14,.04)
env=np.ones(N);
for h in [2+2*i+o for i in range(6) for o in(0,.75)]:
    i=int(h*R);k=np.arange(int(.25*R))/R;env[i:i+len(k)]*=1-.6*np.exp(-k*14)
L+=mus*env;Rr+=mus*env;x=np.tanh(np.stack([L,Rr],1)*1.1);x[-int(.35*R):]*=np.linspace(1,0,int(.35*R))[:,None]
wavfile.write(sys.argv[1],R,(x/abs(x).max()*.9*32767).astype(np.int16))
