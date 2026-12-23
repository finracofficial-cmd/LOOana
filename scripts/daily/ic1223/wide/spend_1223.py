# -*- coding: utf-8 -*-
"""12/23 10時台 ユーザー「もっと幅広に改善のための分析してくれや」: 広告費の使い道（保存済みファイルだけ）
① 直近4週（11/25〜12/22）を 前から売っている商品／新しく出した商品（出し直しを含む）に分けた損益
② 広告セットの本数・1本あたりの額 ③ 広告セットの大きさ・若さと Meta の購入/1万円（その週の平均＝1）"""
import csv,collections,datetime as dt,math,re
R='/home/user/LOOana/'
src=open(R+'scripts/product_tabs.py').read()
g=dict(csv=csv,collections=collections,datetime=dt,re=re,SALES=R+'data/daily/daily_sales.csv',AD=R+'data/daily/daily_ad.csv',SNAP=R+'data/budget-snapshots.csv',INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')],g); exec(src[src.index('def _mixed_qty'):src.index('def block(')],g)
base=next(v for k,v in g.items() if callable(v) and getattr(v,'__code__',None) and 'ALIAS' in v.__code__.co_names and v.__code__.co_argcount==1 and k!='series')
out=[]
def P(s=''): out.append(s); print(s)
def days(a,b):
    a,b=dt.date.fromisoformat(a),dt.date.fromisoformat(b); r=[]
    while a<=b: r.append(a.isoformat()); a+=dt.timedelta(1)
    return r
AD=collections.defaultdict(lambda:collections.Counter()); FIRST={}
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv')):
    b=base(r['campaign']); AD[b][r['date']]+=float(r['cost'])
CF={}
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv')):
    k=(base(r['campaign']),r['adset']); CF[k]=min(CF.get(k,'9'),r['date'])
P0=collections.defaultdict(lambda:'9')
for (b,_),d in CF.items(): P0[b]=min(P0[b],d)
def pl(n,D):
    camp=g['CAMP'].get(n,n); s=[r for r in g['series'](n) if r['date'] in D]
    net=sum(g['S'][n].get(d,[0,0])[0]-g['S'][n].get(d,[0,0])[1] for d in D); cg=sum(r['cost'] or 0 for r in s)
    return sum(AD[camp][d] for d in D), net-cg
P('■ ① 直近4週（11/25〜12/22・28日）の商品ごとの損益（粗利−広告費。カタログ全部（テスト）の広告費は下に1行）')
D=set(days('2026-11-25','2026-12-22')); rows=[]
for n in g['S']:
    c=g['CAMP'].get(n,n); 
    try: sp,gp=pl(n,D)
    except Exception as e: print('skip',n,e); continue
    if sp<=0 and gp<=0: continue
    rows.append((n,c,sp,gp,P0[c]))
newset={'2WAY防眩サンバイザー','クリア仕上げガラスクロス','ナノガラス爪やすり','裏起毛タッチ防寒グローブ','ビジュアル耳かき','ワイパーリフレッシュツール','ドアサイド収納ボックス','スライド式スティック茶こし','伸縮ワックス洗車ブラシ','右打ち用グリップトレーナー','姿勢サポートチェア','壁掛けディスペンサー','車用フロントガラス凍結防止カバー','防風あったか裏起毛パンツ','むくみ取りかっさ','車用ヒートシートクッション','高見えレザードアポケット','高級車用ヘッドレスト＆腰用サポート','健康サンダル','静電気ペット毛取りグローブ','ポータブルヒートシーラー','携帯電動シェーバー','油膜除去＆撥水ガラスクリーナー','ソーラー充電式トランクセンサーライト','電動スピンスクラバー','伸縮式2WAY洗車モップ','ホットビューラー','3WAY着る電気ブランケット','2WAYシートボックス'}
A=[r for r in rows if r[2]>0 and r[0] not in newset]; B=[r for r in rows if r[2]>0 and r[0] in newset]; C=[r for r in rows if r[2]<=0]
for t,x in (('前から売っている商品',A),('この4週に新しく出した・出し直した商品',B),('広告を出していない商品',C)):
    sp=sum(r[2] for r in x); gp=sum(r[3] for r in x)
    P(f"  {t}: {len(x)}本｜広告費 {sp:,.0f}（1日 {sp/28:,.0f}）｜粗利 {gp:,.0f}｜損益 {gp-sp:+,.0f}（1日 {(gp-sp)/28:+,.0f}）"+(f"｜倍率 {gp/sp:.2f}" if sp else ''))
    if x is not C:
        for r in sorted(x,key=lambda r:-(r[3]-r[2])): P(f"     {r[0]}｜広告費 {r[2]:,.0f}｜損益 {r[3]-r[2]:+,.0f}｜倍率 {r[3]/r[2]:.2f}")
cat=sum(AD[c][d] for c in AD if 'カタログ' in c for d in D); P(f"  カタログ全部（テスト）の広告費 {cat:,.0f}（1日 {cat/28:,.0f}）")
lo=[r for r in B if r[3]<r[2]]; P(f"  新しく出した中の赤字 {len(lo)}本 {sum(r[3]-r[2] for r in lo):+,.0f}（1日 {sum(r[3]-r[2] for r in lo)/28:+,.0f}）／黒字 {len(B)-len(lo)}本 {sum(r[3]-r[2] for r in B if r[3]>=r[2]):+,.0f}")
P(); P('■ ② 1日に動いていた広告セットの本数（1日500円以上）・1本あたりの広告費・上位3本の割合')
DAY=collections.defaultdict(lambda:collections.Counter()); PUR=collections.defaultdict(lambda:collections.Counter())
for r in csv.DictReader(open(R+'data/daily/daily_ad_video.csv')):
    k=(r['campaign'],r['adset']); DAY[r['date']][k]+=float(r['cost']); PUR[r['date']][k]+=int(float(r['purchases'] or 0))
for a,b in (('2026-07-20','2026-07-31'),('2026-08-24','2026-08-30'),('2026-09-21','2026-09-27'),('2026-10-19','2026-10-25'),('2026-11-06','2026-11-12'),('2026-12-01','2026-12-07'),('2026-12-15','2026-12-21')):
    dd=days(a,b); m=[sum(v>=500 for v in DAY[d].values()) for d in dd]; t=[sum(DAY[d].values()) for d in dd]
    top=[sum(sorted(DAY[d].values(),reverse=True)[:3])/sum(DAY[d].values()) for d in dd]
    P(f"  {a[5:]}〜{b[5:]}: {sum(m)/len(m):.1f}本｜1本あたり {sum(t)/sum(m):,.0f}円/日｜上位3本 {sum(top)/len(top):.0%}｜合計 {sum(t)/len(t):,.0f}円/日")
P(); P('■ ③ 広告セットの週（10/05〜12/20・7日ごと）: その週の全体の 購入/1万円 を1としたときの比（合計で計算）')
W=[days((dt.date(2026,10,5)+dt.timedelta(7*i)).isoformat(),(dt.date(2026,10,11)+dt.timedelta(7*i)).isoformat()) for i in range(11)]
S=collections.defaultdict(lambda:[0,0.,0.,0]); G=collections.defaultdict(lambda:[0,0.,0.,0])
for dd in W:
    sp=collections.Counter(); pu=collections.Counter()
    for d in dd:
        for k,v in DAY[d].items(): sp[k]+=v
        for k,v in PUR[d].items(): pu[k]+=v
    r=sum(pu.values())/sum(sp.values())
    for k,v in sp.items():
        if v<5000 or 'カタログ' in k[0]: continue
        z='①7万円未満（1日1万円未満）' if v<70000 else '②7〜14万円' if v<140000 else '③14〜21万円' if v<210000 else '④21万円以上（1日3万円以上）'
        a=S[z]; a[0]+=1; a[1]+=v; a[2]+=v*r; a[3]+=pu[k]
        f=CF.get((base(k[0]),k[1]),dd[0]); age=(dt.date.fromisoformat(dd[0])-dt.date.fromisoformat(f)).days
        z='①出した週' if age<0 or age<7 else '②2〜4週目' if age<28 else '③2〜3か月目' if age<90 else '④4か月目〜'
        a=G[z]; a[0]+=1; a[1]+=v; a[2]+=v*r; a[3]+=pu[k]
for t,X in (('大きさ',S),('出してから',G)):
    P('  '+t)
    for k in sorted(X): a=X[k]; P(f"    {k}: {a[0]}本週・広告費 {a[1]:,.0f}・購入 {a[3]}・見込み {a[2]:.0f} → ×{a[3]/a[2]:.2f}（±{2/math.sqrt(a[3]):.0%}）")
open('spend_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
