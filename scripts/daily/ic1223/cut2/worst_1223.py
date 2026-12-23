# -*- coding: utf-8 -*-
"""12/23 10時台 ユーザー「なんでこんな過去最悪のパフォーマンスなの？」 7/17〜12/22 の中で、いまの7日がどの位置かと、何が違うか（保存済みファイルだけ）"""
import csv,collections,datetime
R='/home/user/LOOana/'; out=[]; P=lambda s: out.append(s)
NET=collections.defaultdict(int); AD=collections.defaultdict(float); CL=collections.Counter(); IM=collections.Counter(); VC=collections.Counter()
for r in csv.DictReader(open(R+'data/daily/daily_sales.csv')): NET[r['date']]+=int(r['gross'])-int(r['disc'])
for r in csv.DictReader(open(R+'data/daily/daily_ad.csv')): AD[r['date']]+=float(r['cost'])
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv')): CL[r['date']]+=int(r['link_clicks'] or 0); IM[r['date']]+=int(r['imp'] or 0); VC[r['date']]+=float(r['cost'])
src=open(R+'scripts/product_tabs.py').read()
g=dict(csv=csv,collections=collections,datetime=datetime,SALES=R+'data/daily/daily_sales.csv',AD=R+'data/daily/daily_ad.csv',SNAP=R+'data/budget-snapshots.csv',INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')],g); exec(src[src.index('def _mixed_qty'):src.index('def block(')],g)
CO=collections.defaultdict(float)
for n in g['S']:
    for r in g['series'](n): CO[r['date']]+=r['cost'] or 0
D=sorted(d for d in NET if '2026-07-17'<=d<='2026-12-22')
def a7(i):
    w=D[i-6:i+1]; ad=sum(AD[d] for d in w); gp=sum(NET[d]-CO[d] for d in w); c=sum(CL[d] for d in w); im=sum(IM[d] for d in w)
    return dict(end=D[i],p=(gp-ad)/7,r=gp/ad,ad=ad/7,cpc=ad/c,cl=c/7,cpm=1000*ad/im,ctr=c/im,gpc=gp/c)
A=[a7(i) for i in range(6,len(D))]
for k,nm,rev in (('p','利益/日',0),('r','倍率',0),('ad','広告費/日',0),('cl','広告を押して来た人/日',0),('cpc','1人呼ぶ値段',1),('cpm','見せる値段',1),('ctr','押す割合',0),('gpc','来た1人から残る粗利',0)):
    v=A[-1][k]; s=sorted((x[k] for x in A),reverse=bool(rev)); rank=s.index(v)+1; b=min(A,key=lambda x:x[k]) if not rev else max(A,key=lambda x:x[k])
    P(f"{nm}: いまの7日 {v:,.4g}・{len(A)}個の7日の中で悪いほうから {rank}番目（いちばん悪いのは {b['end']} 終わりの {b[k]:,.4g}）")
for e in ('2026-07-28','2026-10-04','2026-11-12','2026-11-24','2026-12-12','2026-12-22'):
    x=next(q for q in A if q['end']==e); P(f"  {e} まで7日: 利益 {x['p']:,.0f}・倍率 {x['r']:.2f}・広告費 {x['ad']:,.0f}・来た人 {x['cl']:,.0f}・1人 {x['cpc']:.0f}円・残る粗利 {x['gpc']:.0f}円")
open(R+'scripts/daily/ic1223/cut2/worst_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
