# -*- coding: utf-8 -*-
"""12/28 10:4x ユーザー「全体平均cvrと各商品のcpaみてるとうーん」「つまりどうするば？」
今日（途中）の店全体 CVR を同じ時刻の過去日と、商品ごとの CPA（キャンペーン広告費÷その商品の全部の注文）を7日（12/21〜27）と比べる。
今日の数字は 10:4x の取得を転記（Shopify 来訪610・完了10／商品別注文、Meta キャッシュ 01:42:54Z）。"""
import csv, math, collections
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(int(k)+1)) if m>0 else 1.0
out=[]
# ① 店全体 CVR（0〜10時台・祝日なし 12/15〜12/27）
H=collections.defaultdict(lambda:[0,0])
for r in csv.DictReader(open('data/daily/daily_sessions_hour.csv',encoding='utf-8')):
    if '2026-12-15'<=r['date']<='2026-12-27' and int(r['hour'])<=10:
        H[r['date']][0]+=int(r['visits']); H[r['date']][1]+=int(r['buy'])
rates=sorted(b/v for v,b in H.values())
tv,tb=610,10; base=sum(b for v,b in H.values())/sum(v for v,b in H.values())
out.append(f"① 店全体 CVR 0〜10時台: 今日 {tb}/{tv}={tb/tv:.2%}（10時台は途中）｜過去13日 真ん中 {rates[len(rates)//2]:.2%}・{rates[0]:.2%}〜{rates[-1]:.2%}・今日より低い日 {sum(x<tb/tv for x in rates)}/13")
out.append(f"   過去の割合 {base:.2%} なら見込み {tv*base:.1f}件 → {tb}件以下 {le(tb,tv*base):.1%}")
# ② 商品ごとの CPA
A=collections.defaultdict(float)
for r in csv.DictReader(open('data/daily/daily_ad.csv',encoding='utf-8')):
    if '2026-12-21'<=r['date']<='2026-12-27': A[r['campaign']]+=float(r['cost'])
W={'ナノガラス脱毛パッド':56,'W固定スマホ車載ホルダー':50,'油膜除去＆撥水ガラスクリーナー':34,'4-in-1マルチクリーナー':25,
   'ソーラー充電式トランクセンサーライト':23,'ワイド水切りワイパー':18,'クリップ式ソーラーセンサーライト':13,'快適マジックインソール':13,'クリアビューレインガードフィルム':11}
T={'カタログ全部（テスト）':(4730,None),'ソーラー充電式トランクセンサーライト':(4004,1),'油膜除去＆撥水ガラスクリーナー':(3924,3),'W固定スマホ車載ホルダー':(3917,1),
   'ナノガラス脱毛パッド':(3814,0),'4-in-1マルチクリーナー':(3283,1),'クリップ式ソーラーセンサーライト':(2866,1),'ワイド水切りワイパー':(2787,1),
   'バランスケアスリッパv3':(1873,0),'快適マジックインソール v5':(1746,0),'クリアビューレインガードフィルムv2':(1308,1)}
def a7(name):
    key={'快適マジックインソール':'快適マジックインソール','クリアビューレインガードフィルム':'クリアビューレインガードフィルム'}.get(name,name)
    return sum(v for k,v in A.items() if k.startswith(key) or key in k)
out.append("② 商品の CPA（広告費÷その商品の全部の注文）｜7日 12/21〜27 → 今日10:42まで｜7日の CPA なら今日の見込み件数 → 今日の件数以下の確率")
tot_e=tot_o=0
for n,(c,o) in T.items():
    base=n.replace('v2','').replace(' v5','').replace('v3','').strip()
    if o is None: out.append(f"   {n}: 今日 広告費 {c:,}円（商品に配らない）"); continue
    w=W.get(base)
    if not w: out.append(f"   {n}: 今日 広告費 {c:,}円・注文 {o}（試し中・7日の比べなし）"); continue
    cpa7=a7(base)/w; m=c/cpa7; tot_e+=m; tot_o+=o
    out.append(f"   {n}: 7日 {cpa7:,.0f}円 → 今日 {c/o:,.0f}円" if o else f"   {n}: 7日 {cpa7:,.0f}円 → 今日 注文0（広告費 {c:,}円）")
    out[-1]+=f"｜見込み {m:.1f}件 → {o}件以下 {le(o,m):.0%}"
out.append(f"   7日の比べのある9商品の合計: 見込み {tot_e:.1f}件 → 実際 {tot_o}件・この数以下 {le(tot_o,tot_e):.0%}")
open('scripts/daily/ic1228/h10/cvr_cpa_1043.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
