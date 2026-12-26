import numpy as np, wave
SR=44100;T=32.5;N=int(SR*T);t=np.arange(N)/SR;out=np.zeros((N,2))
rng=np.random.default_rng(3)
def lp(x,a):
    y=np.empty_like(x);s=0.0
    for i in range(len(x)):s+=a*(x[i]-s);y[i]=s
    return y
def env(t0,t1,a=.5,r=.8):
    e=np.clip((t-t0)/a,0,1)*np.clip((t1-t)/r,0,1);return e
def add(sig,g=1,pan=0):
    out[:,0]+=sig*g*(1-pan)/1;out[:,1]+=sig*g*(1+pan)/1
def pad(freqs,t0,t1,g,bright=.3):
    s=np.zeros(N);m=(t>=t0-.1)&(t<t1+1.2);tt=t[m]
    for f in freqs:
        for d in (-.12,0,.11):
            ph=rng.random()*6.28;w=2*np.pi*f*(1+d/100)*tt+ph
            s[m]+=np.sin(w)+bright*np.sin(2*w)/2+bright*.5*np.sin(3*w)/3
    return s*env(t0,t1+1.0,1.2,1.2)*g/len(freqs)
n2f=lambda n:440*2**((n-69)/12)
# chord plan (A minor): Am F C G ... builds
chords=[(0,4.2,[45,57,60,64]),(4.2,8.4,[41,57,60,65]),(8.4,11.6,[48,55,60,64]),(11.6,16.4,[43,55,59,62]),
        (16.4,19.4,[45,57,60,64,69]),(19.4,22.4,[41,57,60,65,69]),(22.4,25.4,[48,55,60,64,67]),(25.4,28.2,[43,55,59,62,67,71]),
        (28.2,32.5,[45,57,60,64,69,72])]
for a,b,ns in chords:
    g=.10 if a<16 else .14 if a<27 else .17
    add(pad([n2f(n) for n in ns],a,b,g,.25 if a<16 else .45))
    add(np.sin(2*np.pi*n2f(ns[0]-12)*t)*env(a,b+.6,.3,.6)*(.05 if a<16 else .09))  # sub bass
# piano-ish plucks (melody) in the quiet parts and the ending
def pluck(f,t0,g=.12,dec=2.2):
    m=(t>=t0)&(t<t0+3);tt=t[m]-t0;s=np.zeros(N);s[m]=(np.sin(2*np.pi*f*tt)+.4*np.sin(4*np.pi*f*tt)*np.exp(-tt*3))*np.exp(-tt*dec)*np.clip(tt/.004,0,1);return s*g
mel=[(0.4,76),(1.6,72),(2.8,71),(5.0,72),(6.2,74),(7.4,76),(9.0,79),(10.2,76),(12.0,74),(13.4,72),(14.8,71),(28.6,76),(29.6,79),(30.6,81),(31.6,84)]
for tt0,n in mel:add(pluck(n2f(n),tt0,.10 if tt0<28 else .13),pan=.15)
# drums: heartbeat in D, driving in E and F
def kick(t0,g=.5):
    m=(t>=t0)&(t<t0+.5);tt=t[m]-t0;s=np.zeros(N);f=50+90*np.exp(-tt*28);s[m]=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*9);return s*g
def snare(t0,g=.25):
    m=(t>=t0)&(t<t0+.4);tt=t[m]-t0;s=np.zeros(N);s[m]=rng.standard_normal(m.sum())*np.exp(-tt*16)+.5*np.sin(2*np.pi*190*tt)*np.exp(-tt*20);return s*g
for x in np.arange(11.8,16.2,.9):add(kick(x,.35));add(kick(x+.22,.22))
bt=60/120
for x in np.arange(16.4,27.6,bt):add(kick(x,.45))
for x in np.arange(16.4+bt,27.6,bt*2):add(snare(x,.18))
for x in np.arange(22.4,27.6,bt/2):add(snare(x,.05))
# riser into the peak, big hit, cymbal swell
m=(t>=24.6)&(t<27.0);tt=t[m]-24.6;rz=np.zeros(N);rz[m]=rng.standard_normal(m.sum())*(tt/2.4)**2*.25;add(rz-lp(rz,.08))
add(kick(27.0,.8));m=(t>=27)&(t<31);tt=t[m]-27;cy=np.zeros(N);cy[m]=rng.standard_normal(m.sum())*np.exp(-tt*1.2)*.12;add(cy-lp(cy,.3))
# phone hits the ground
m=(t>=9.75)&(t<10.2);tt=t[m]-9.75;ph=np.zeros(N);ph[m]=(rng.standard_normal(m.sum())*np.exp(-tt*40)*.6+np.sin(2*np.pi*1800*tt)*np.exp(-tt*30)*.3);add(ph,.8)
# the fall: thud
m=(t>=19.0)&(t<19.5);tt=t[m]-19.0;th=np.zeros(N);th[m]=np.sin(2*np.pi*(70+60*np.exp(-tt*20))*tt)*np.exp(-tt*10);add(th,.6)
# rain bed (quieter on the mountain), city hum
rn=rng.standard_normal(N);rn=rn-lp(rn,.2);rl=np.where(t<22.4,.05,np.where(t<28.2,.035,.045));add(rn*rl,1,-.2)
rn2=rng.standard_normal(N);rn2=rn2-lp(rn2,.2);add(rn2*rl*.9,1,.2)
add(lp(rng.standard_normal(N),.01)*.15*np.where(t<16.4,1,.4))
# fades, normalize
out*=np.clip(t/.4,0,1)[:,None]*np.clip((T-t)/1.5,0,1)[:,None]
out/=np.max(np.abs(out))/0.85
w=wave.open('music.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype(np.int16).tobytes());w.close();print('ok')
