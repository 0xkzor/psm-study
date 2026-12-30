"""Halves of a page photo, big enough to read: python tools/half.py PDFPAGE [u|l|b] -> raw/t/h_NNNNu.jpg (upper) / l (lower)"""
import cv2,sys
n=int(sys.argv[1]);w=sys.argv[2] if len(sys.argv)>2 else 'b';a=cv2.imread(f'raw/jpg/{n:04d}.jpg');h=a.shape[0]
for k,(p,q) in dict(u=(0,.52),l=(.48,1)).items():
    if w in(k,'b'):
        c=a[int(p*h):int(q*h)];f=1500/c.shape[1];cv2.imwrite(f'raw/t/h_{n:04d}{k}.jpg',cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_CUBIC),[1,88])
