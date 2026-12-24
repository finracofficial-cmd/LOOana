import re,runpy,io,contextlib
b=io.StringIO()
with contextlib.redirect_stdout(b): g=runpy.run_path('scripts/daily/ic1225/fix/fix_1225.py')
S,W,A,row=g['S'],g['W'],g['A'],g['row']
import csv
I={}
for r in csv.DictReader(open('data/daily/daily_ad_video.csv',encoding='utf-8')): I[r['ad_id']]=(r['campaign'],r['adset'],r['ad'])
GM={'4-in-1':.69,'ノーズ':.70,'インソール':.80,'ソーラー':.74,'油膜':.77}
sec=False
for l in open('scripts/daily/o1224/prod_profit_1224.txt',encoding='utf-8'):
    if l.startswith('■ 7日'): sec=True; continue
    if sec and '｜' in l:
        f=l.strip().split('｜')
        for k in GM:
            if k in f[0] and 'クリップ' not in f[0]:
                try: s,c=float(f[2].replace(',','')),float(f[3].replace(',','')); GM[k]=(s-c)/s
                except Exception: pass
out=[]
for i,n in I.items():
    if '2026-12-24' not in A[i] or A[i]['2026-12-24'][0]<300: continue
    k=[k for k in GM if k in n[0] and 'クリップ' not in n[0]]
    if not k: continue
    out.append(f'■ {n} 粗利率 {GM[k[0]]:.0%}')
    for t,d in (('昨日',W(0,0)),('7日',W(6,0)),('前の7日',W(13,7)),('その前の14日',W(27,14))):
        x=S([i],d)
        if x[0]>=1000: out.append(row(t,x,GM[k[0]]))
open('scripts/daily/ic1225/fix/more_1225.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
