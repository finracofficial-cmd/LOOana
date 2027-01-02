# -*- coding: utf-8 -*-
"""1/3 朝（1/2分）。形は1/2 ユーザー「各指標で商品毎・広告毎のパフォーマンス。何で評価するんだっけ。カタログ経由も計算できない？」
商品＝全部の注文（入口別に分ける）。利益A＝自分の広告費だけ引く／利益B＝カタログがその商品に使った分も引く。広告＝印つき(utm_content)の注文だけ。"""
import json,re,csv,collections
B='scripts/daily/o0102/'
src=open(B+'review_0103.py',encoding='utf-8').read(); ns={'print':lambda *a,**k:None}
exec(src.split("out=[]; p=")[0],ns)
P,AD,COST,short,DS=ns['P'],ns['AD'],ns['COST'],ns['short'],ns['DS']
W={'1/2':DS[6:],'4日':DS[3:],'7日':DS}
out=[]
def p(*a): out.append(' '.join(map(str,a))); print(out[-1])
CAMP={'52550574686812':'W固定スマホ車載ホルダー','52595643809212':'スマートノーズEMS美顔器','52564932932612':'4-in-1マルチクリーナー','52596003370012':'ナノコーティングスプレー','52583270619412':'ワイド水切りワイパー','52593610180412':'油膜除去＆撥水ガラスクリーナー','52587769765412':'クリアビューレインガードフィルム','52593614043412':'ソーラー充電式トランクセンサーライト','52595649083012':'高見えレザードアポケット','52594661623612':'クリップ式ソーラーセンサーライト','6982162094208':'ナノガラス脱毛パッド','52595437221212':'伸縮ガラスクリーナー'}
CAT='6966272711008'
E=collections.defaultdict(lambda:[0,0.0]); CS=collections.defaultdict(lambda:[0,0,0.0]); AO=collections.defaultdict(lambda:[0,0.0,0.0]); seen=collections.Counter()
for r in json.load(open(B+'utm_prod_1227_0102_raw.json',encoding='utf-8'))['data']['a']['tableData']['rows']:
    t=short(r['product_title'])
    if not t or t.startswith('VIP'): continue
    o,q=int(r['orders']),float(r['net_items_sold']); s=float(r['gross_sales'])+float(r['discounts']); g=s-(0 if t=='優先配送' else COST[t])*q
    c=r['order_utm_campaign']; d=r['day']
    k='カタログ' if c==CAT else ('自分の広告' if CAMP.get(c)==t else ('印なし' if not c else 'ほかの広告'))
    if k=='ほかの広告' and c not in CAMP: seen[c,t]+=o
    E[d,t,k][0]+=o; E[d,t,k][1]+=g
    if k=='カタログ': CS[d,t][0]+=o; CS[d,t][1]+=q; CS[d,t][2]+=g
    if c and c!=CAT: x=AO[d,r['order_utm_content']]; x[0]+=o if t!='優先配送' else 0; x[1]+=s; x[2]+=g
p('知らないキャンペーンからの注文',dict(seen))
CC=collections.defaultdict(lambda:[0.0,0]); 
for l in json.load(open(B+'meta_catalog_prod_1227_0102_raw.json',encoding='utf-8'))['data']['data'].splitlines()[1:]:
    v=next(csv.reader([l.strip()])); t=short(v[0].split(', ',1)[1]); CC[t][0]+=float(v[1]); CC[t][1]+=int(v[3]) if v[3]!='null' else 0
ps=sorted({t for (d,t) in AD if AD[d,t]>0 and t in CAMP.values()},key=lambda t:-sum(P[d,t][3]-AD[d,t] for d in DS))
p('\n■ 商品 7日（12/27〜1/2）')
for t in ps:
    L=[t]
    for k,ds in W.items():
        o,_,s,g=[sum(P[d,t][i] for d in ds) for i in range(4)]; a=sum(AD[d,t] for d in ds)
        L.append(f'{k}: 注文{o} 広告{a:.0f} CPA{a/o if o else 0:.0f} 利益{g-a:+.0f} {(g-a)/s if s else 0:.0%}')
    s=sum(P[d,t][2] for d in DS); g=sum(P[d,t][3] for d in DS); a=sum(AD[d,t] for d in DS); o=sum(P[d,t][0] for d in DS); c=CC[t][0]
    L.append(f'20%上限CPA{(g-0.2*s)/o:.0f}'); L.append(f'カタログ費{c:.0f}込み利益{g-a-c:+.0f} {(g-a-c)/s:.0%}')
    L.append('入口 '+' '.join(f'{k}{sum(E[d,t,k][0] for d in DS)}' for k in ('自分の広告','カタログ','ほかの広告','印なし')))
    p(' ｜ '.join(L))
p('\n■ 広告1本ずつ（印つきの注文だけ）')
ALIAS={'52575817432012':'52550574687012','52575817434812':'52550574687012'}
A=collections.defaultdict(lambda:[0,0,0,0]); N={}
for l in json.load(open(B+'meta_ad_1227_0102_raw.json',encoding='utf-8'))['data']['data'].splitlines()[1:]:
    d,s_,n,i,co,im,cl,v=[x.strip().strip('"\\') for x in l.split(',')]
    z=lambda x:0 if x=='null' else float(x); x=A[d,i]; x[0]+=z(co);x[1]+=z(im);x[2]+=z(cl);x[3]+=z(v); N[i]=(s_,n)
O=collections.defaultdict(lambda:[0,0.0,0.0]); un=collections.Counter()
for (d,c),v in AO.items():
    c=ALIAS.get(c,c)
    if c not in N: un[c]+=v[0]; continue
    for j in range(3): O[d,c][j]+=v[j]
p('広告に結びつかない印',dict(un))
live=[i for i in N if A['2027-01-02',i][0]>1000 and i!='6966272711208']
for i in sorted(live,key=lambda i:-(sum(O[d,i][2] for d in DS)-sum(A[d,i][0] for d in DS))):
    L=[' '.join(N[i])]
    for k,ds in W.items():
        co,im,cl,v=[sum(A[d,i][j] for d in ds) for j in range(4)]; o,s,g=[sum(O[d,i][j] for d in ds) for j in range(3)]
        L.append(f'{k}: 費{co:.0f} CPM{co/im*1000:.0f} 押す{cl/im:.2%} 1人{co/cl:.0f} 100人{o/cl*100:.1f}件 注文{o} CPA{co/o if o else 0:.0f} 利益{g-co:+.0f} {(g-co)/s if s else 0:.0%}')
    im,cl,v=[sum(A[d,i][j] for d in DS) for j in (1,2,3)]; L.append(f'3秒{v/im:.0%} 見た人押す{cl/v:.1%}')
    p(' ｜ '.join(L))
p('\n■ カタログ 7日（見せた費用と、カタログの印で売れた分）')
ts=sorted(set(CC)|{t for (d,t) in CS},key=lambda t:-(sum(CS[d,t][2] for d in DS)-CC[t][0])); T=[0,0,0,0]
for t in ts:
    o,q,g=[sum(CS[d,t][j] for d in DS) for j in range(3)]; c,k=CC[t]; T=[T[0]+c,T[1]+o,T[2]+q,T[3]+g]
    if c>=1400 or o: p(t,f'費{c:.0f} 押す{k} 注文{o} 個{q:.0f} 粗利{g:.0f} 差{g-c:+.0f}','自分の広告あり' if t in ps else '広告なし')
tot=sum(AD[d,'カタログ全部（テスト）'] for d in DS); p('商品別の合計',[round(x) for x in T],'カタログ全体の広告費',round(tot),'差引',round(T[3]-tot))
for nme,f in (('広告なし',lambda t:t not in ps),('自分の広告あり',lambda t:t in ps)):
    c=sum(CC[t][0] for t in ts if f(t)); g=sum(CS[d,t][2] for t in ts if f(t) for d in DS); o=sum(CS[d,t][0] for t in ts if f(t) for d in DS); p(nme,round(c),'注文',o,'粗利',round(g),'倍率',round(g/c,2))
open(B+'perf_0103.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
