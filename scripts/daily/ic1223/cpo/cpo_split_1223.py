# -*- coding: utf-8 -*-
"""12/23 ユーザー「一件あたりの広告費の上がった原因は？注文が減ったのは広告費を下げたから？前者はcpmのせい？」（保存済みファイルだけ）
1件売る広告費 ＝ 見せる値段 ÷1000 ÷ 押す割合 ÷ 押した人の注文の割合。注文 ＝ 広告費 ÷ 1件売る広告費（どちらも対数で割り振り）"""
import csv,collections,datetime,json,math
R='/home/user/LOOana/'; out=[]; P=lambda s='': out.append(s)
S=json.load(open('shop_1434_raw.json'))['data']; OD={r['day']:int(r['orders']) for r in S['od']['tableData']['rows']}
AD=collections.defaultdict(float); CL=collections.Counter(); IM=collections.Counter()
for r in csv.DictReader(open(R+'data/daily/daily_ad.csv')): AD[r['date']]+=float(r['cost'])
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv')): CL[r['date']]+=int(r['link_clicks'] or 0); IM[r['date']]+=int(r['imp'] or 0)
def rng(a,b):
    d=datetime.date.fromisoformat(a); e=datetime.date.fromisoformat(b); L=[]
    while d<=e: L.append(str(d)); d+=datetime.timedelta(1)
    return L
def m(ds):
    k=len(ds); a=sum(AD[d] for d in ds); c=sum(CL[d] for d in ds); i=sum(IM[d] for d in ds); o=sum(OD[d] for d in ds)
    return dict(ad=a/k,o=o/k,cpm=1000*a/i,ctr=c/i,cvr=o/c,cpo=a/o,cpc=a/c)
H=[l.strip().split(',') for l in json.load(open('meta_hourly_1434_raw.json'))['data']['data'].splitlines()[1:]]
def t(hs):
    q=[x for x in H if int(x[1].strip('"')[:2]) in hs]; a=sum(float(x[2]) for x in q); i=sum(int(x[3]) for x in q); c=sum(int(x[4]) for x in q)
    o=sum(int(r['orders']) for r in S['o']['tableData']['rows'] if int(r['hour_of_day']) in hs); return dict(ad=a,o=o,cpm=1000*a/i,ctr=c/i,cvr=o/c,cpo=a/o,cpc=a/c)
A={'7月後半':m(rng('2026-07-17','2026-07-31')),'11/6〜12':m(rng('2026-11-06','2026-11-12')),'12/1〜13':m(rng('2026-12-01','2026-12-13')),'12/15〜22':m([d for d in rng('2026-12-15','2026-12-22')]),'12/21〜22':m(rng('2026-12-21','2026-12-22')),'今日 0〜11時台':t(range(0,12)),'今日 12時〜14:34':t(range(12,15)),'今日 14:34 まで':t(range(0,15))}
P('時期｜広告費/日｜注文/日｜1件売る広告費｜1,000回見せる値段｜1,000回で押す人｜1人呼ぶ値段｜押した100人の注文')
for n,x in A.items(): P(f"{n}｜{x['ad']:,.0f}｜{x['o']:.0f}｜{x['cpo']:,.0f}｜{x['cpm']:,.0f}｜{1000*x['ctr']:.1f}｜{x['cpc']:.0f}｜{100*x['cvr']:.2f}")
def dec(a,b):
    x,y=A[a],A[b]; L=(y['cpo']-x['cpo'])/math.log(y['cpo']/x['cpo']); f=lambda k,s: s*math.log(y[k]/x[k])*L
    c,p,v=f('cpm',1),f('ctr',-1),f('cvr',-1); tot=y['cpo']-x['cpo']
    P(f"[{a} → {b}] 1件売る広告費 {x['cpo']:,.0f} → {y['cpo']:,.0f}（{tot:+,.0f}）＝ 見せる値段 {c:+,.0f}（×{y['cpm']/x['cpm']:.2f}・{c/tot:.0%}）＋押す人の減り {p:+,.0f}（×{y['ctr']/x['ctr']:.2f}・{p/tot:.0%}）＋押した人が買う割合 {v:+,.0f}（×{y['cvr']/x['cvr']:.2f}・{v/tot:.0%}）")
    L=(y['o']-x['o'])/math.log(y['o']/x['o']); s=math.log(y['ad']/x['ad'])*L; q=-math.log(y['cpo']/x['cpo'])*L; T=y['o']-x['o']
    P(f"    注文/日 {x['o']:.0f} → {y['o']:.0f}（{T:+.0f}）＝ 広告費を減らした分 {s:+.0f}（{s/T:.0%}）＋1件売る広告費が上がった分 {q:+.0f}（{q/T:.0%}）")
dec('7月後半','12/15〜22'); dec('11/6〜12','12/15〜22'); dec('11/6〜12','12/21〜22')
x,y=A['12/15〜22'],A['今日 0〜11時台']; P(f"今日の午前 ÷ 12/15〜22: 見せる値段 ×{y['cpm']/x['cpm']:.2f}・押す人 ×{y['ctr']/x['ctr']:.2f}・買う割合 ×{y['cvr']/x['cvr']:.2f}（終日どうしではないので目安）")
open('cpo_split_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
