import subprocess, re, os, sys
from concurrent.futures import ThreadPoolExecutor
from classes import *
names=list(CLASS); same=bad=has=0
def job(x):
    a,r=x; out=subprocess.run(['nice','./all3',SHAPE[a],r]+[CLASS[n][1] for n in names],capture_output=True,text=True).stdout.split(':')[1].split(); res=[]
    for n,b in zip(names,map(int,out)):
        S=set(); starts=['0'] if n not in('FF4','CD10') else ['0','1','-1','2','-2','3','-3','4','-4','5','-5']; tot=0
        for st in starts:
            o=subprocess.run(['nice','./front3x',SHAPE[a],CLASS[n][1],'3',r,'30000000','1'],capture_output=True,text=True,env=os.environ|{'ALL':'1','START':st}).stdout
            m=re.search(r'copies: (\d+).*?, (\d+) different',o)
            if m and m[1]=='3': tot+=int(m[2])
            elif m and m[1]=='1': tot='one'
        res.append((a,r,n,b,tot))
    return res
J=[(a,r) for a in SHAPE for r in (('1','0') if a in 'ESHRGJ' else ('1',))]
with ThreadPoolExecutor(8) as ex:
    for R in ex.map(job,J):
        for a,r,n,b,t in R:
            if t=='one': continue
            if b==t or n in('FF4','CD10') and b<=t<=2*b: same+=1; has+=b>0   # these two: a figure and its mirror image are met from two starts
            else: bad+=1; print('DIFFERENT',a,r,n,'by trying all',b,'front3g',t,flush=True)
print('three pieces: same',same,'(with figures:',has,') different',bad)
