# -*- coding: utf-8 -*-
"""直近3日の倍率・利益が、10/11〜12/06 の3日ずつの窓（重なりあり）の中でどこにいるか"""
import os, io, contextlib, math
os.chdir('/home/user/LOOana'); ns={'__name__':'w1209'}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1209.py',encoding='utf-8').read(), ns)
agg,ACCT,WIN,ALLD=ns['agg'],ns['ACCT'],ns['WIN'],ns['ALLD']
D=[d for d in ALLD if '2026-10-11'<=d<='2026-12-09']
day={}
for d in D:
    WIN['b_'+d]=[d]; N,DC,Q,K=agg([d],'b_'+d); gp=sum(N.values())-sum(K.values()); day[d]=(gp,ACCT([d]))
win=[]
for i in range(len(D)-2):
    ds=D[i:i+3]; gp=sum(day[d][0] for d in ds); ad=sum(day[d][1] for d in ds); win.append((ds[0],gp/ad,(gp-ad)/3))
last=win[-1]; past=[w for w in win if w[0]<='2026-12-04']
lo_m=sum(1 for w in past if w[1]<=last[1]); lo_p=sum(1 for w in past if w[2]<=last[2])
out=[f"直近3日（{last[0]}〜）倍率 {last[1]:.3f}・利益/日 {last[2]:,.0f}",
     f"10/11〜12/06 の3日の窓 {len(past)} 個のうち、倍率がこれ以下 {lo_m} 個・利益がこれ以下 {lo_p} 個",
     '倍率の低い窓: '+', '.join(f"{w[0]} {w[1]:.2f}" for w in sorted(past,key=lambda w:w[1])[:6]),
     '利益の低い窓: '+', '.join(f"{w[0]} {w[2]:,.0f}" for w in sorted(past,key=lambda w:w[2])[:6])]
open('/home/user/LOOana/scripts/daily/ic1210/drop/band3_1210.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
