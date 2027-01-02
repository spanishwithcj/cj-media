import numpy as np,json,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,sosfiltfilt
sr,x=wavfile.read('vo.wav');x=x/32768.
def cut(a,b,f=.012):
    y=x[int(a*sr):int(b*sr)].copy();n=int(f*sr);y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n);return y
def slow(y,k):
    wavfile.write('t.wav',sr,(y*32767).astype('int16'))
    r=subprocess.run(f'ffmpeg -v error -y -i t.wav -af rubberband=tempo={k}:formant=preserved t2.wav',shell=True)
    if r.returncode: subprocess.run(f'ffmpeg -v error -y -i t.wav -af atempo={k} t2.wav',shell=True,check=True)
    return wavfile.read('t2.wav')[1]/32768.
# inicio de la S en "vas a"
hp=butter(6,4500,'hp',fs=sr,output='sos');seg=sosfilt(hp,x[int(16.2*sr):int(17.05*sr)])
e=[(round(16.2+i*.02,2),float(np.sqrt((seg[int(i*.02*sr):int((i+1)*.02*sr)]**2).mean()))) for i in range(42)]
print([(a,round(b*1000,1)) for a,b in e])
sib=[a for a,b in e if b>.35*max(q for _,q in e)];print('S',sib[0],sib[-1])
# sílabas: [nombre, inicio, fin]
F=(5.66,6.46,[['qué',5.66,5.795],['va',5.795,5.90],['sa',5.90,6.02],['ce',6.02,6.165],['roy',6.165,6.46]])
N=(32.53,33.33,[['qué',32.53,32.645],['va',32.645,32.765],['sa',32.765,32.895],['ce',32.895,33.035],['roy',33.035,33.33]])
W=(7.88,11.56,[['Qué',7.88,8.4],['vas',8.4,9.38],['a',9.38,10.0],['hacer',10.0,11.02],['hoy',11.02,11.56]])
V=(16.24,17.02,[['va',16.24,sib[0]],['sa',sib[0],17.02]])
A=(23.545,24.32,[['a',23.545,23.85],['cer',23.85,24.32]])
R=(32.88,33.33,[['ce',32.88,33.035],['roy',33.035,33.33]])
out=np.zeros(int(60*sr));plays=[];t=.12
def say(a,b,gap=.25):
    global t
    y=cut(a,b);i=int(t*sr);out[i:i+len(y)]+=y;s=t;t+=len(y)/sr+gap;return s
def es(c,k=1,gap=.35):
    global t
    y=cut(c[0],c[1])
    if k!=1:y=slow(y,k)
    i=int(t*sr);out[i:i+len(y)]+=y;d=len(y)/sr
    n=140;h=len(y)//n;pk=[float(np.abs(y[j*h:(j+1)*h]).max()) for j in range(n)];m=max(pk)
    plays.append(dict(s=t,d=d,k=k,pk=[p/m for p in pk],syl=[[q[0],(q[1]-c[0])/(c[1]-c[0]),(q[2]-c[0])/(c[1]-c[0])] for q in c[2]]));t+=d+gap
M={}
M['A']=0;es(F,1,.35)
M['B']=t;say(0,2.2,.1);M['B2']=t;say(2.3,4.02,.3)
M['C']=t;t+=.2;es(W,1,.35)
M['D']=t;say(12.62,15.5,.2);es(V,1,.35);es(V,.6,.4)
M['E']=t;say(18.08,22.05,.2);es(A,1,.35);es(A,.6,.4)
M['F']=t;say(25.36,27.32,.2);es(R,.45,.35);es(R,1,.4)
M['G']=t;say(30.38,31.7,.2);es(N,.5,.4);es(N,1,.5)
M['H']=t;say(34.33,35.95,.35);es(N,.7,.45);M['gap']=t;t+=1.5
M['I']=t;say(36.86,40.05,.12);T=round(t*30)/30;M['T']=T
out=out[:int(T*sr)]
v=out/np.abs(out).max()
# efectos
fx=np.zeros_like(out);cues=[]
def put(f,at,g):
    y=wavfile.read(f)[1]/32768.;y=y/np.abs(y).max()*g;i=max(0,int(at*sr));y=y[:len(fx)-i];fx[i:i+len(y)]+=y
for k in 'BCDEFGHI':put('w1.wav',M[k]-.15,.16)
for k in 'DEF':put('pop.wav',M[k]+1.75,.3)
for j in range(5):put('toc.wav',M['B']+.1+j*.28,.14)
# música propia, suave: acordes punteados + bombo, 96 bpm
b=60/96;mu=np.zeros(len(out)+sr*3);ch=[[57,60,64,67],[53,57,60,64],[48,55,60,64],[55,59,62,67]]
f=lambda m:440*2**((m-69)/12)
def note(at,m,d,g):
    n=int(d*sr);q=np.arange(n)/sr;y=(np.sin(2*np.pi*f(m)*q)+.35*np.sin(4*np.pi*f(m)*q)*np.exp(-q*6))*np.exp(-q*3.2)*np.minimum(1,q/.006)*g
    i=int(at*sr)
    if i<len(mu):y=y[:len(mu)-i];mu[i:i+len(y)]+=y
k=0
while k*b/2<T:
    c=ch[(k//8)%4];note(k*b/2,c[[0,2,1,3,2,1,3,2][k%8]]+12,1.2,.25)
    if k%8==0:note(k*b/2,c[0]-12,2.2,.5)
    if k%4==0:
        n=int(.2*sr);q=np.arange(n)/sr;y=np.sin(2*np.pi*(50*q+18*(1-np.exp(-q*30))/3))*np.exp(-q*18)*.5;i=int(k*b/2*sr);mu[i:i+n]+=y
    k+=1
mu=mu[:len(out)];mu/=np.abs(mu).max()
env=np.abs(v);lp=butter(2,4,'lp',fs=sr,output='sos');env=np.clip(sosfiltfilt(lp,env)*6,0,1)
mu=mu*.13*(1-.5*env);n=int(.25*sr);mu[-n:]*=np.linspace(1,0,n)
mix=v*.85+fx+mu;wavfile.write('mix.wav',sr,(np.clip(mix,-1,1)*32767).astype('int16'))
json.dump(dict(M=M,plays=plays),open('data.json','w'));print(M);print([(round(p['s'],2),round(p['d'],2)) for p in plays])
