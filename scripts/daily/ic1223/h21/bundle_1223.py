# -*- coding: utf-8 -*-
"""12/23 21時台 ユーザー「セット購入も増やしたいわな」: 11/23〜12/23 21:04 の注文を1件ずつ数える。
2個以上買う人は、どの商品・どの広告（動画）から来ているか／1件の儲けはいくら違うか／別の商品の組み合わせ／セール前の価格（12/18 23:35）の前後。
VIP特典・優先配送の行は個数から除く。原価は w1222 の表（ナノガラス脱毛パッドは 753 で置いた・壁掛けディスペンサーなどは代表値）。"""
import json,re,pickle,collections,math,datetime,csv
out=[]; P=out.append
W=pickle.load(open('/tmp/rep1222w.pkl','rb')); COST=dict(W['COST']); COST['ナノガラス脱毛パッド']=753
nm=lambda x: re.sub(r'【[^】]*】','',x).replace('LOOTY','').strip()
L=collections.defaultdict(list)
for f in ('ord_1208_1223_raw.json','ord_1123_1207_raw.json'):
    d=json.load(open(f))['data']
    for k in d:
        if k=='pr': continue
        for r in d[k]['tableData']['rows']:
            if not r['product_title'] or int(r['net_items_sold'])<=0: continue
            z=nm(r['product_title'])
            L[r['order_name']].append((z,int(r['net_items_sold']),float(r['gross_sales']),float(r['discounts'])))
U={}; A=json.load(open('/home/user/LOOana/scripts/daily/ic1223/h21/ordutm_1123_1207_raw.json'))['data']; A.update(json.load(open('ordutm_1208_1223_raw.json'))['data'])
for k in A:
    for r in A[k]['tableData']['rows']:
        if r['order_name'] and (float(r['gross_sales'])>0 or int(r['orders'])>0): U[r['order_name']]=(r['order_utm_campaign'],r['order_utm_content'],r['new_or_returning_customer'])
O={}
for o,v in L.items():
    g=[x for x in v if 'VIP' not in x[0] and x[0]!='優先配送']
    if not g: continue
    u=sum(x[1] for x in g); net=sum(x[2]+x[3] for x in v)
    O[o]=dict(u=u,kinds=len(g),lines=g,net=net,cost=sum(x[1]*COST.get(x[0],1200) for x in g),disc=sum(x[3] for x in g),pri=any(x[0]=='優先配送' for x in v))
n=len(O); miss=sorted({x[0] for v in O.values() for x in v['lines'] if x[0] not in COST})
P(f'対象: {n}注文（11/23〜12/23 21:04・31日）・注文番号 {min(O)}〜{max(O)}・広告の印の表とつながった {sum(o in U for o in O)}・原価の表に無い商品 {miss}')
def se(a,b): return math.sqrt(a/b*(1-a/b)/b) if b else 0
P('① 1注文の個数')
for lb,c in (('1個',lambda v:v['u']==1),('2個',lambda v:v['u']==2),('3個',lambda v:v['u']==3),('4個以上',lambda v:v['u']>=4)):
    S=[v for v in O.values() if c(v)]; g=sum(v['net']-v['cost'] for v in S)
    P(f"  {lb}: {len(S)}件（{len(S)/n:.1%}）・1件の売上 {sum(v['net'] for v in S)/len(S):,.0f}・1件の粗利 {g/len(S):,.0f}円・粗利の合計に占める割合 {g/sum(v['net']-v['cost'] for v in O.values()):.0%}")
two=[v for v in O.values() if v['u']>=2]
P(f"  2個以上 {len(two)}件（{len(two)/n:.1%}）= 同じ商品だけ {sum(v['kinds']==1 for v in two)}・別の商品が入る {sum(v['kinds']>1 for v in two)}（全注文の {sum(v['kinds']>1 for v in two)/n:.1%}）")
one=[v for v in O.values() if v['u']==1]; t2=[v for v in O.values() if v['u']==2 and v['kinds']==1]
g1=sum(v['net']-v['cost'] for v in one)/len(one); g2=sum(v['net']-v['cost'] for v in t2)/len(t2)
P(f"  同じ商品2個の1件の粗利 {g2:,.0f}円 − 1個 {g1:,.0f}円 = +{g2-g1:,.0f}円")
nd=[v for v in t2 if v['disc']==0]; P(f"  同じ商品2個で割引なし: {len(nd)}件（{len(nd)/len(t2):.1%} of 2個）")
P('② 商品ごと（その商品だけの注文・20件以上）: 注文・2個以上の割合・うち3個以上・1注文の個数')
Q=collections.defaultdict(list)
for o,v in O.items():
    if v['kinds']==1: Q[v['lines'][0][0]].append(v['u'])
for z,v in sorted(Q.items(),key=lambda x:-sum(u>=2 for u in x[1])/len(x[1])):
    if len(v)>=15: P(f"  {z}｜{len(v)}｜{sum(u>=2 for u in v)/len(v):.0%}（±{2*se(sum(u>=2 for u in v),len(v)):.0%}）｜3個以上 {sum(u>=3 for u in v)}｜{sum(v)/len(v):.2f}")
P('③ 同じ商品で、広告（動画）ごと: 注文・2個以上の割合（印つきの注文・15件以上）')
AN={}
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv',encoding='utf-8')):
    kk=list(r.keys()); AN[r.get('ad_id')]=f"{r.get('adset') or r.get('adset_name')}/{r.get('ad') or r.get('ad_name')}"
AN.update({'52575817434812':'W固定（主）','52575817432012':'W固定（主）','52592442991012':'ガラス sabu2'})
R=collections.defaultdict(list)
for o,v in O.items():
    if o in U: R[(U[o][0],U[o][1])].append(v)
for k,v in sorted(R.items(),key=lambda x:-len(x[1])):
    if len(v)<15: continue
    z='印なし（全部の商品）' if k[1] in (None,'None','') else 'カタログ全部（テスト）（全部の商品）' if k[1]=='Facebook_UA' else collections.Counter(x['lines'][0][0] for x in v).most_common(1)[0][0]; b=sum(x['u']>=2 for x in v)
    P(f"  {z}｜{AN.get(k[1],k[1])}｜{len(v)}｜{b/len(v):.0%}（±{2*se(b,len(v)):.0%}）｜1件の粗利 {sum(x['net']-x['cost'] for x in v)/len(v):,.0f}円")
P('④ 初めて買う人・前にも買った人')
for t in ('New','Returning'):
    v=[O[o] for o in O if o in U and U[o][2]==t]
    if v: b=sum(x['u']>=2 for x in v); P(f"  {t}｜{len(v)}｜2個以上 {b/len(v):.1%}｜別の商品が入る {sum(x['kinds']>1 for x in v)/len(v):.1%}")
P('⑤ 別の商品を一緒に買った組（多い順）')
C=collections.Counter()
for v in O.values():
    z=sorted({x[0] for x in v['lines']})
    for i in range(len(z)):
        for j in range(i+1,len(z)): C[(z[i],z[j])]+=1
for k,c in C.most_common(12): P(f"  {k[0]} ＋ {k[1]}: {c}件")
CNT=collections.Counter(x[0] for v in O.values() if v['kinds']>1 for x in v['lines']); P('  組に入っている商品: '+'・'.join(f'{z} {c}' for z,c in CNT.most_common(8)))
P('⑥ セール前の価格の表示（12/18 23:35）の前後: 2個以上の割合')
def rng(lb,S): b=sum(v['u']>=2 for v in S); P(f"  {lb}: {len(S)}件・2個以上 {b}（{b/len(S):.1%}・±{2*se(b,len(S)):.1%}）・1注文 {sum(v['u'] for v in S)/len(S):.2f}個・1件の粗利 {sum(v['net']-v['cost'] for v in S)/len(S):,.0f}円")
num=lambda o:int(o[1:])
# 注文番号は日の順に続いている（12/08〜12/15 は #33627〜#34090 の 464件で抜けなし）
cnt=collections.Counter()
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_utm_content.csv')): cnt[r['date']]+=int(r['orders'])
b0=33627+sum(cnt[f'2026-12-{d:02d}'] for d in range(8,12)); e0=33627+sum(cnt[f'2026-12-{d:02d}'] for d in range(8,19))-1
bef=[v for o,v in O.items() if b0<=num(o)<=e0]; aft=[v for o,v in O.items() if num(o)>e0]; old=[v for o,v in O.items() if num(o)<b0]
P(f'  （12/12 の最初 #{b0}・12/19 の最初 #{e0+1}）')
rng('11/23〜12/11（それより前）',old); rng('前 12/12〜12/18',bef); rng('後 12/19〜12/23 21:04',aft)
td=[v for o,v in O.items() if num(o)>=34455]; rng('うち今日 12/23',td)
P('⑦ 同じ広告費で、2個以上の割合が上がると（目安）')
d=n/31; P(f"  1日の注文（31日の平均）{d:.0f}件 → いま 約55件で計算: 2個以上の割合が +5ポイント = 1日 +{55*.05:.1f}件 × +{g2-g1:,.0f}円 = +{55*.05*(g2-g1):,.0f}円/日")
P(f"  倍率 1.25 に使ってよい1件の広告費: 1個 {g1/1.25:,.0f}円・2個 {g2/1.25:,.0f}円")
P('⑧ 新しい車グッズ（出してからの全部の注文・11/23 からの分）')
for z in ('ソーラー充電式トランクセンサーライト','油膜除去＆撥水ガラスクリーナー','高見えレザードアポケット'):
    v=[x for x in O.values() if any(l[0]==z for l in x['lines'])]
    P(f"  {z}: {len(v)}注文・2個以上 {sum(x['u']>=2 for x in v)}（{sum(x['u']>=2 for x in v)/len(v):.0%}）・この商品の個数 {sum(l[1] for x in v for l in x['lines'] if l[0]==z)}")
open('bundle_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
