import cv2,numpy as np
p=cv2.imread('test/pine.png',-1); b=p[...,:3].astype(np.float32); m=(p[...,3]>120).astype(np.float32); acc=b*m[...,None]; w=m.copy(); out=acc.copy(); ww=w.copy()
for k in (3,7,15,31,63): B=cv2.blur(acc,(k,k)); W=cv2.blur(w,(k,k)); f=(ww<.01)&(W>1e-4); out[f]=(B/np.maximum(W,1e-6)[...,None])[f]; ww[f]=1
cv2.imwrite('data/pine.webp',np.dstack([out,p[...,3]]).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90]); a=p[...,3:]/255.; cv2.imwrite('test/pine.jpg',(b*a+np.array([90,60,40])*(1-a)).astype(np.uint8))
