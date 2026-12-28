# -*- coding: utf-8 -*-
"""12/28 ユーザー「売れなくなった商品の要因（年末・冬・大掃除…）」 商品ごとに 期間別の 1人呼ぶ値段・1,000回値段・押す割合・Metaカート率・来た100人の注文・広告費1万円の注文"""
import json,re,collections,math
D='scripts/daily/ic1228/why/'
s=json.load(open(D+'shop_raw.json'))['data']['s']['tableData']['rows']
m=json.load(open(D+'meta_raw.json'))['data']['data']
P={'A 12/07-13':('2026-12-07','2026-12-13'),'B 12/14-20':('2026-12-14','2026-12-20'),'C 12/21-25':('2026-12-21','2026-12-25'),'D 12/26-28':('2026-12-26','2026-12-28')}
def per(d):
    for k,(a,b) in P.items():
        if a<=d<=b: return k
PROD={'ナノガラス脱毛パッド':['ナノガラス脱毛パッド'],'4-in-1マルチクリーナー':['4-in-1マルチクリーナー'],'快適マジックインソール':['快適マジックインソール'],
'ソーラー充電式トランクセンサーライト':['ソーラー充電式トランクセンサーライト'],'ワイド水切りワイパー':['ワイド水切りワイパー'],'伸縮ガラスクリーナー':['伸縮ガラスクリーナー'],
'クリアビューレインガードフィルム':['クリアビューレインガードフィルム'],'W固定スマホ車載ホルダー':['W固定スマホ車載ホルダー'],'油膜除去＆撥水ガラスクリーナー':['油膜除去＆撥水ガラスクリーナー'],
'クリップ式ソーラーセンサーライト':['クリップ式ソーラーセンサーライト']}
O=collections.defaultdict(lambda:collections.Counter())
for r in s:
    t=r['product_title'] or ''
    for p,keys in PROD.items():
        if any(k in t for k in keys) and not (p=='伸縮ガラスクリーナー' and '油膜' in t):
            O[p][per(r['day'])]+=int(r['orders'])
M=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0,0,0]))
for line in m.split('\n')[1:]:
    f=line.strip().split(',')
    if len(f)<6: continue
    d,c=f[0],f[1]; v=[0 if x=='null' else float(x) for x in f[2:6]]
    for p,keys in PROD.items():
        if any(k in c for k in keys) and not (p=='伸縮ガラスクリーナー' and '油膜' in c):
            a=M[p][per(d)]
            for i in range(4): a[i]+=v[i]
out=['商品｜期間｜広告費/日｜1,000回値段｜押す割合｜1人呼ぶ値段｜Metaカート÷クリック｜注文/日｜押した100人の注文｜広告費1万円の注文']
for p in PROD:
    for k,(a,b) in P.items():
        days=(int(b[-2:])-int(a[-2:])+1)
        c,i,cl,ca=M[p][k]; o=O[p][k]
        if c==0 and o==0: continue
        out.append(f"{p}｜{k}｜{c/days:,.0f}｜{c/i*1000 if i else 0:,.0f}｜{cl/i if i else 0:.2%}｜{c/cl if cl else 0:.0f}円｜{ca/cl if cl else 0:.1%}｜{o/days:.1f}｜{100*o/cl if cl else 0:.2f}｜{o/c*10000 if c else 0:.2f}")
    out.append('')
open(D+'why_weak.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
