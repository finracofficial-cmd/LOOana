# -*- coding: utf-8 -*-
"""12/23 14:34 ユーザー「1件あたりの広告費ってドユコトだ？ 利益取れてた時はどん感じだった？ 今日は何するべき、なんで午前悪かった？今は普通？」
時期ごとに 1件の粗利・1件売る広告費・1件の残り・件数。今日は 14:34 まで（途中）"""
import csv,collections,datetime,json,math,re
R='/home/user/LOOana/'; out=[]; P=lambda s='': out.append(s)
S=json.load(open('shop_1434_raw.json'))['data']
OD={r['day']:(int(r['orders']),float(r['gross_sales'])+float(r['discounts'])) for r in S['od']['tableData']['rows']}
AD=collections.defaultdict(float); CL=collections.Counter()
for r in csv.DictReader(open(R+'data/daily/daily_ad.csv')): AD[r['date']]+=float(r['cost'])
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv')): CL[r['date']]+=int(r['link_clicks'] or 0)
NET=collections.defaultdict(int)
for r in csv.DictReader(open(R+'data/daily/daily_sales.csv')): NET[r['date']]+=int(r['gross'])-int(r['disc'])
src=open(R+'scripts/product_tabs.py').read()
g=dict(csv=csv,collections=collections,datetime=datetime,SALES=R+'data/daily/daily_sales.csv',AD=R+'data/daily/daily_ad.csv',SNAP=R+'data/budget-snapshots.csv',INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')],g); exec(src[src.index('def _mixed_qty'):src.index('def block(')],g)
CO=collections.defaultdict(float)
for n in g['S']:
    for r in g['series'](n): CO[r['date']]+=r['cost'] or 0
bad=[(d,NET[d],OD[d][1]) for d in NET if d in OD and '2026-07-17'<=d<='2026-12-22' and abs(NET[d]-OD[d][1])>1]
P(f"売上の照合（保存ファイル ↔ 今回の取得）で合わない日: {len(bad)}日 {bad[:4]}")
def rng(a,b):
    d=datetime.date.fromisoformat(a); e=datetime.date.fromisoformat(b); L=[]
    while d<=e: L.append(str(d)); d+=datetime.timedelta(1)
    return L
P('時期｜件/日｜1件の売上｜1件の粗利｜1件売る広告費｜1件の残り｜倍率｜利益/日｜広告を押した100人の注文｜1人呼ぶ値段')
def line(nm,ds):
    o=sum(OD[d][0] for d in ds); net=sum(OD[d][1] for d in ds); co=sum(CO[d] for d in ds); ad=sum(AD[d] for d in ds); cl=sum(CL[d] for d in ds); k=len(ds)
    gp=net-co; P(f"{nm}｜{o/k:.0f}｜{net/o:,.0f}｜{gp/o:,.0f}｜{ad/o:,.0f}｜{(gp-ad)/o:+,.0f}｜{gp/ad:.2f}｜{(gp-ad)/k:+,.0f}｜{100*o/cl:.2f}｜{ad/cl:.0f}円")
line('7月後半（7/17〜31）',rng('2026-07-17','2026-07-31')); line('9月（9/1〜30）',rng('2026-09-01','2026-09-30')); line('10月',rng('2026-10-01','2026-10-31'))
line('11/6〜12',rng('2026-11-06','2026-11-12')); line('12/1〜13',rng('2026-12-01','2026-12-13')); line('12/15〜18（平日）',rng('2026-12-15','2026-12-18')); line('12/19〜20（土日）',rng('2026-12-19','2026-12-20'))
line('12/21（月）',['2026-12-21']); line('12/22（火）',['2026-12-22'])
COST=g['COST']
H=[l.strip().split(',') for l in json.load(open('meta_hourly_1434_raw.json'))['data']['data'].splitlines()[1:]]
mh={int(x[1].strip('"')[:2]):(float(x[2]),int(x[3]),int(x[4])) for x in H}; ad=sum(v[0] for v in mh.values()); cl=sum(v[2] for v in mh.values())
co=0;o=OD['2026-12-23'][0]; net=OD['2026-12-23'][1]; q=0
nm=lambda t: re.sub(r'【[^】]*】','',t).replace('LOOTY','').replace('️','').strip()
for r in S['p']['tableData']['rows']:
    if not r['product_title'] or not int(r['net_items_sold']): continue
    n=nm(r['product_title']); c=COST.get(n)
    if n=='ナノガラス脱毛パッド': c=740 if r['product_variant_title'] in ('マットブラック','ピンク') else 757
    assert isinstance(c,(int,float)), (n,c)
    co+=c*int(r['net_items_sold']); q+=int(r['net_items_sold'])
gp=net-co
P(f"今日 12/23（14:34 まで・途中）｜{o}件・{q}個｜{net/o:,.0f}｜{gp/o:,.0f}｜{ad/o:,.0f}｜{(gp-ad)/o:+,.0f}｜{gp/ad:.2f}｜{gp-ad:+,.0f}（広告費 {ad:,.0f}・粗利 {gp:,.0f}）｜{100*o/cl:.2f}｜{ad/cl:.0f}円")
# 時間のかたまり
sh=json.load(open('../h13/shop_h13_raw.json'))['data']; hs=collections.defaultdict(lambda:[0,0,0,0]); ho=collections.defaultdict(int)
wd=[d for d in rng('2026-12-01','2026-12-22') if d!='2026-12-14' and datetime.date.fromisoformat(d).weekday()<5]
K=('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')
for r in sh['sh']:
    if r['day'] in wd:
        a=hs[int(r['hour_of_day'])]
        for i,k in enumerate(K): a[i]+=int(r[k])
for r in sh['oh']:
    if r['day'] in wd: ho[int(r['hour_of_day'])]+=int(r['orders'])
T={int(r['hour_of_day']):[int(r[k]) for k in K] for r in S['h']['tableData']['rows']}
TO={int(r['hour_of_day']):int(r['orders']) for r in S['o']['tableData']['rows']}
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(k+1)) if k>=0 else 0
P(); P(f"■ 時間のかたまり（平日 {len(wd)}日 12/01〜22 の同じ時間の割合からの見込み）")
for lab,rg in (('0〜11時台',range(0,12)),('12時〜14:34',range(12,15)),('通し',range(0,15))):
    n=sum(T[h][0] for h in rg); c=sum(T[h][1] for h in rg); oo=sum(TO.get(h,0) for h in rg)
    N=sum(hs[h][0] for h in rg); mc=n*sum(hs[h][1] for h in rg)/N; mo=n*sum(ho[h] for h in rg)/N; sp=sum(mh[h][0] for h in rg); k=sum(mh[h][2] for h in rg)
    P(f"  {lab}: 来訪 {n}・カート {c}（{c/n:.1%}｜平日 {mc/n:.1%}・見込み {mc:.1f}・この数以下 {le(c,mc):.1%}・以上 {1-le(c-1,mc):.0%}）・注文 {oo}（来た100人 {100*oo/n:.1f}｜平日 {100*mo/n:.1f}・見込み {mo:.1f}・この数以下 {le(oo,mo):.0%}・以上 {1-le(oo-1,mo):.0%}）・広告費 {sp:,.0f}・1件 {sp/oo:,.0f}円・1人 {sp/k:.0f}円")
open('cpo_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
