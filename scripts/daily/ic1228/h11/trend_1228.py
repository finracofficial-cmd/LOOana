# -*- coding: utf-8 -*-
"""12/28 ユーザー「なんでこのサイトこんな悪くなったんだろう 過去からの推移として」 7/17〜12/22 の中で、いまの7日がどの位置かと、何が違うか（保存済みファイルだけ）"""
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
D=sorted(d for d in NET if '2026-07-17'<=d<='2026-12-27')
# 商品ごとの日別利益（1万円/日以上の商品の数を出すため）
PP=collections.defaultdict(lambda: collections.defaultdict(float))
for n in g['S']:
    for r in g['series'](n): PP[n][r['date']]+= (r.get('profit') or 0)
B=[('7/17〜31','2026-07-17','2026-07-31'),('8月','2026-08-01','2026-08-31'),('9月','2026-09-01','2026-09-30'),('10月','2026-10-01','2026-10-31'),('11月','2026-11-01','2026-11-30'),('12/1〜13','2026-12-01','2026-12-13'),('12/14〜27','2026-12-14','2026-12-27')]
P('期間 ｜ 利益/日 ｜ 広告費/日 ｜ 倍率 ｜ 来た人/日 ｜ 1人呼ぶ値段 ｜ 見せる値段 ｜ 押す割合 ｜ 来た1人の粗利 ｜ 1万円/日以上の商品')
for nm,a,b in B:
    w=[d for d in D if a<=d<=b]; n=len(w)
    ad=sum(AD[d] for d in w); gp=sum(NET[d]-CO[d] for d in w); c=sum(CL[d] for d in w); im=sum(IM[d] for d in w)
    big=sum(1 for k in PP if sum(PP[k][d] for d in w)/n>=10000)
    P(f"{nm} ｜ {(gp-ad)/n:,.0f} ｜ {ad/n:,.0f} ｜ {gp/ad:.2f} ｜ {c/n:,.0f} ｜ {ad/c:.0f}円 ｜ {1000*ad/im:,.0f}円 ｜ {c/im:.2%} ｜ {gp/c:.0f}円 ｜ {big}本")
open(R+'scripts/daily/ic1228/h11/trend_1228.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
