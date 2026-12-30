"""Whole page photo at a readable size: python tools/view.py PRINTEDPAGE ... -> raw/t/v_pNNNN.jpg"""
import cv2,sys
sys.path.insert(0,'tools');from pagemap import pdf
for p in map(int,sys.argv[1:]):
    a=cv2.imread(f'raw/str/{pdf(p):04d}.jpg');f=min(1.,1500/a.shape[0]);cv2.imwrite(f'raw/t/v_p{p:04d}.jpg',cv2.resize(a,None,fx=f,fy=f,interpolation=cv2.INTER_AREA),[1,80])
