"""해 진 뒤 푸른 시간의 하늘: 지평선 잔광, 얇은 구름. src/dusk.hdr"""
import numpy as np, cv2
W,H=4096,2048; rg=np.random.default_rng(4)
th=(np.arange(H)+.5)/H*np.pi; el=np.pi/2-th; az=(np.arange(W)+.5)/W*2*np.pi-np.pi     # 가운데 = Blender의 +x? 방향은 아래에서 맞춘다
A,E=np.meshgrid(az,el); d=np.stack([np.cos(E)*np.cos(A),np.cos(E)*-np.sin(A),np.sin(E)],-1).astype(np.float32); up=np.clip(d[...,2],0,1)
def lerp(t,pts): xs=[p[0] for p in pts]; return np.stack([np.interp(t,xs,[p[1][i] for p in pts]) for i in range(3)],-1)
S=lerp(up,[(0,(.30,.31,.40)),(.06,(.245,.27,.39)),(.2,(.135,.18,.33)),(.5,(.060,.098,.225)),(1,(.034,.060,.155))]).astype(np.float32)
sun=np.array([-.86,-.5,0.]); c=np.clip((d*sun).sum(-1),0,1); glow=(c**3*np.exp(-up*7))[...,None]; S+=glow*np.array([.62,.30,.13]); S+=(c**9*np.exp(-up*16))[...,None]*np.array([.5,.20,.05])
def nz(px,py,s):                                             # 구름: 하늘 평면에 투영한 잡음
    g=np.pad(np.random.default_rng(s).random((256,256)).astype(np.float32),4,mode='wrap'); return cv2.remap(g,(px%256+4).astype(np.float32),(py%256+4).astype(np.float32),cv2.INTER_CUBIC)
px,py=d[...,0]/(up+.10),d[...,1]/(up+.10); q=0;w=0;a=1
wx=nz(px*1.1+40,py*1.1+9,90)*1.6
for k in range(7): f=1.05*2.03**k; q=q+a*nz(px*f*.55+17*k+wx,py*f*1.5+5*k+wx,k); w+=a; a*=.56
q/=w; m=np.clip((q-.47)/.20,0,1); m=m*m*(3-2*m)*np.clip(up/.05,0,1)
lit=S.mean(-1,keepdims=True)*np.array([1.12,1.04,1.10])+glow*np.array([.42,.16,.08])+.012; S=S*(1-.62*m[...,None])+lit*.62*m[...,None]
S[E<0]=np.array([.10,.115,.16]); cv2.imwrite('src/dusk.hdr',S[...,::-1].astype(np.float32)); cv2.imwrite('test/dusk.jpg',np.clip((S[::4,::4,::-1]*1.6)**(1/2.2)*255,0,255))
