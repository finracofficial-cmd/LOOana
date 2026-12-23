# -*- coding: utf-8 -*-
"""12/23 11:50 ユーザー「この３日の急落を織り込んで何やるべきかだよね？まずは。」
商品ごとに 3日（12/21〜23 途中）と 7日（12/17〜23 途中）の倍率、今の日予算を並べる。今日の分は 11:50 までの Shopify・Meta（道具で取得した値）"""
import csv, collections, datetime, math
R='/home/user/LOOana/'
src=open(R+'scripts/product_tabs.py',encoding='utf-8').read()
g=dict(csv=csv,collections=collections,datetime=datetime,SALES=R+'data/daily/daily_sales.csv',AD=R+'data/daily/daily_ad.csv',SNAP=R+'data/budget-snapshots.csv',INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')],g); exec(src[src.index('def _mixed_qty'):src.index('def block(')],g)
NET=collections.defaultdict(float)
for r in csv.DictReader(open(g['SALES'],encoding='utf-8')): NET[(r['name'],r['date'])]+=float(r['gross'])-abs(float(r['disc']))
CO=collections.defaultdict(float)
for n in g['S']:
    try: ser=g['series'](n)
    except Exception: continue
    for r in ser: CO[(n,r['date'])]+=(r['cost'] or 0)
AD=collections.defaultdict(float)
for r in csv.DictReader(open(g['AD'],encoding='utf-8')):
    c=r['campaign']; c='快適マジックインソール' if c.startswith('快適マジックインソール') else g['_camp'](c)
    AD[(c,r['date'])]+=float(r['cost'])
# 今日 11:50 まで（Shopify 個数・売上／Meta 広告費）
T={'W固定スマホ車載ホルダー':(2,7960,4969),'スマートノーズEMS美顔器':(1,6980,3944),'ソーラー充電式トランクセンサーライト':(1,4980,4079),
 'クリアビューレインガードフィルム':(1,3980,2182),'伸縮ガラスクリーナー':(2,7960,3533),'ナノガラス脱毛パッド':(1,3980,7623),'油膜除去＆撥水ガラスクリーナー':(1,3980,4517),
 'ワイド水切りワイパー':(0,0,2681),'快適マジックインソール':(0,0,3295),'高見えレザードアポケット':(0,0,3597),'4-in-1マルチクリーナー':(0,0,3468)}
OTHER=5259+2415+2541
C=dict(g['COST'])
def ds(a,b):
    d=datetime.date.fromisoformat(a); e=datetime.date.fromisoformat(b); o=[]
    while d<=e: o.append(d.isoformat()); d+=datetime.timedelta(1)
    return o
out=[]; tg=0; ta=OTHER
BUD={'ナノガラス脱毛パッド':20000,'スマートノーズEMS美顔器':11000,'ソーラー充電式トランクセンサーライト':10000,'W固定スマホ車載ホルダー':13000,'油膜除去＆撥水ガラスクリーナー':9500,
 '高見えレザードアポケット':8000,'快適マジックインソール':8000,'4-in-1マルチクリーナー':7500,'ワイド水切りワイパー':6000,'伸縮ガラスクリーナー':9000,'クリアビューレインガードフィルム':5500}
rows=[]
for n,(q,net,ad) in T.items():
    c=C[n]; c=c if isinstance(c,(int,float)) else sum(c.values())/len(c)
    gp0=net-q*c; tg+=gp0; ta+=ad
    def w(a,b,today):
        D=ds(a,b); gp=sum(NET[(n,d)]-CO[(n,d)] for d in D); s=sum(AD[(n,d)] for d in D)
        return (gp+gp0*today, s+ad*today)
    g2,s2=w('2026-12-21','2026-12-22',0); g3,s3=w('2026-12-21','2026-12-22',1); g7,s7=w('2026-12-16','2026-12-22',0); h7,t7=w('2026-12-17','2026-12-22',1)
    p=(net/q if q else None)
    rows.append((n,BUD[n],g3/s3,g3-s3,g7/s7,h7/t7,g7-s7))
for r in sorted(rows,key=lambda r:-r[2]):
    out.append(f"  {r[0]}: 日予算 {r[1]:,}・3日 {r[2]:.2f}（{r[3]:+,.0f}円）・7日 12/16〜22 {r[4]:.2f}（{r[6]:+,.0f}円）・7日 12/17〜23途中 {r[5]:.2f}")
v,ct,od=586,20,9
le=lambda k,m: sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
head=[f"今日 11:50 まで: 来た人 {v}・カート {ct}（{ct/v:.2%}）・注文 {od}・粗利 {tg:,.0f}・広告費 {ta:,}・利益 {tg-ta:+,.0f}・倍率 {tg/ta:.2f}",
 f"  先週の平日の割合なら注文 {v*.0275:.1f}件 → {od}件以下 {le(od,v*.0275):.1%}",
 "店の全部を2割下げた場合の1日の利益の差（目安・日予算 122,500）: "+'・'.join(f"倍率{m} なら {-(m-1)*122500*.2:+,.0f}円" for m in (0.9,1.08,1.25,1.33))]
print('\n'.join(head+out)); open('first_1223.txt','w',encoding='utf-8').write('\n'.join(head+['商品ごと（カタログ全部（テスト）は別）']+out)+'\n')
