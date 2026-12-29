"""Cut-outs: drop the glow left around the product images, separate the blue back from its photo."""
import cv2, numpy as np, sys
T=sys.argv[1]
src=dict(black_f='1798544377093-vka4mj.png',black_b='1798544377786-7qdhbj.png',blue_f='1798544378098-k17s6g.png',
 white_f='1798544378817-glu3qj.png',white_b='1798544182750-1tvz7s.png',beige_f='1798544379513-rwdcj5.png',beige_b='1798544182677-eyq8il.png',
 gray_f='1798544380069-tp7jzq.png',gray_b='1798544381243-dp9kqk.png')
def save(n,bgr,a):
    k=(a>.5).astype(np.uint8); c,l,s,_=cv2.connectedComponentsWithStats(k)
    big=1+np.argmax(s[1:,4]); m=cv2.dilate((l==big).astype(np.uint8),np.ones((5,5)))
    a=a*m
    # pull edge colour from inside so no fringe shows
    core=(a>.98).astype(np.uint8); core=cv2.erode(core,np.ones((3,3)))
    _,lab=cv2.distanceTransformWithLabels(1-core,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    ys,xs=np.nonzero(core); lut=np.zeros((lab.max()+1,3),np.uint8); lut[lab[ys,xs]]=bgr[ys,xs]
    out=np.where(core[...,None]>0,bgr,lut[lab])
    ys,xs=np.nonzero(a>.05); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    cv2.imwrite(f'img/{n}.png',np.dstack([out,(a*255).astype(np.uint8)])[y0:y1,x0:x1]); print(n,x1-x0,y1-y0)
for n,f in src.items():
    im=cv2.imread(T+f,-1); a=im[...,3].astype(np.float32)
    save(n,im[...,:3],np.clip((a-215)/33,0,1))
im=cv2.imread(T+'1798544182593-1lvtau.jpg'); cv2.imwrite('img/blue_macro.jpg',im[1700:3100,2450:3240],[1,94])
s=cv2.resize(im,(1500,1000),interpolation=cv2.INTER_AREA)
hsv=cv2.cvtColor(s,cv2.COLOR_BGR2HSV)
m=np.full(s.shape[:2],cv2.GC_BGD,np.uint8); m[55:1000,360:1045]=cv2.GC_PR_BGD
blue=(cv2.inRange(hsv,(105,150,50),(125,255,255))>0); blue[:, :365]=0; blue[:,1040:]=0
m[blue]=cv2.GC_FGD
m[85:215,615:735]=cv2.GC_FGD; m[60:230,590:770][m[60:230,590:770]==cv2.GC_PR_BGD]=cv2.GC_PR_FGD
m[950:1000,585:905]=cv2.GC_FGD
cv2.grabCut(s,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
a=((m==1)|(m==3)).astype(np.float32); a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((5,5))); a[440:760,560:880]=1
big=cv2.resize(im,(3000,2000),interpolation=cv2.INTER_AREA); A=cv2.GaussianBlur(cv2.resize(a,(3000,2000)),(0,0),2.5)
big=(255*(big/255.)**.82).astype(np.uint8)
save('blue_b',big,np.clip((A-.45)/.4,0,1))
im=cv2.imread(T+'1798544184180-ejltaj.jpg'); print(im.shape)
