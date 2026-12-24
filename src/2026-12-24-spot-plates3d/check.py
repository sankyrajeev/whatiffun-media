"""Measure each plate's spin direction from the FINISHED video (optical flow), without using the answer."""
import cv2,json,sys,os,numpy as np
P=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/params.json')); v=cv2.VideoCapture(sys.argv[1]); pr=None
A=np.zeros((P['ROWS'],P['COLS'])); yy,xx=np.mgrid[-34:35,-46:47]
n=0
while n<120:
    ok,f=v.read()
    if not ok: break
    g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
    if pr is not None:
        fl=cv2.calcOpticalFlowFarneback(pr,g,None,.5,3,15,3,5,1.2,0)
        for j in range(P['ROWS']):
            for i in range(P['COLS']):
                x=round(P['X0']+i*(P['X1']-P['X0'])/(P['COLS']-1)); y=round(P['Y0']+j*(P['Y1']-P['Y0'])/(P['ROWS']-1))
                w=fl[y-34:y+35,x-46:x+47]; A[j,i]+=(xx*w[...,1]-yy*w[...,0]).mean()
    pr=g; n+=1
s=np.sign(A); m=np.sign(s.sum()); print(np.round(A/abs(A).max(),2)); print('odd cells:',[f"{'ABCDEFGH'[i]}{j+1}" for j,i in zip(*np.where(s!=m))])
