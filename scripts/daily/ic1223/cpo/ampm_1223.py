# -*- coding: utf-8 -*-
"""12/23 14:44 ユーザー「metaが買う層を連れてきたってこと？午後から」: 0〜11時台 と 12時〜14:4x に来た人の中身を比べる（途中）"""
import json, collections, math
D = json.load(open('shop_1444_raw.json')); D = D.get('data', D)
R = lambda k: D[k]['tableData']['rows']
NM = {'6982162094208':'ナノガラス脱毛パッド','52550574686812':'W固定スマホ車載ホルダー','6966272711008':'カタログ全部（テスト）','52565416390612':'伸縮ガラスクリーナー',
 '52593610180412':'油膜除去＆撥水ガラスクリーナー','52593614043412':'ソーラー充電式トランクセンサーライト','52585638480412':'スマートノーズEMS美顔器 v2','52564932932612':'4-in-1マルチクリーナー',
 '52592440552412':'快適マジックインソール v4-2','52583270619412':'ワイド水切りワイパー','52592748435012':'高見えレザードアポケット v2','52587769765412':'クリアビューレインガードフィルム v2'}
out = []
def tab(key, f, nm):
    T = collections.defaultdict(lambda: [[0,0,0],[0,0,0]])
    for r in R(key):
        i = 0 if int(r['hour_of_day']) <= 11 else 1
        k = nm(r[f])
        for j, c in enumerate(('sessions','sessions_with_cart_additions','sessions_that_completed_checkout')): T[k][i][j] += int(r[c])
    return T
C = tab('c','utm_campaign', lambda v: '印なし' if v is None else NM.get(v,'ほか（止めた広告など）'))
F = tab('r','referrer_name', lambda v: v or '参照元なし')
B = [[0,0,0,0.0],[0,0,0,0.0]]
for r in R('b'):
    i = 0 if int(r['hour_of_day']) <= 11 else 1
    B[i][0]+=int(r['sessions']); B[i][1]+=int(r['sessions_with_cart_additions']); B[i][2]+=int(r['sessions_that_completed_checkout']); B[i][3]+=int(r['sessions'])*float(r['bounce_rate'])
O = [0,0]
for r in R('o'): O[0 if int(r['hour_of_day'])<=11 else 1] += int(r['orders'])
for T in (C,F):
    for i in (0,1):
        for j in (0,1,2): assert sum(v[i][j] for v in T.values()) == B[i][j], (i,j)
for i,n in ((0,'0〜11時台'),(1,'12時〜14:44')):
    s,c,b,z = B[i]; out.append(f'{n}: 来訪 {s}・カート {c}（{c/s:.1%}）・購入 {b}・すぐ帰った {z/s:.1%}・注文 {O[i]}')
for t,T in (('広告（印）',C),('入口',F)):
    out.append(f'■ {t}｜0〜11時台 来訪（割合）・カート・購入｜12時〜 来訪（割合）・カート・購入')
    for k,v in sorted(T.items(), key=lambda x:-x[1][0][0]):
        a,b=v; out.append(f'{k}｜{a[0]}（{a[0]/B[0][0]:.0%}）・{a[1]}・{a[2]}｜{b[0]}（{b[0]/B[1][0]:.0%}）・{b[1]}・{b[2]}')
    exp = sum(v[1][0]*(v[0][1]/v[0][0]) for v in T.values() if v[0][0])
    out.append(f'午前の割合のまま顔ぶれだけ午後にしたカートの見込み {exp:.1f}（{exp/B[1][0]:.1%}）↔ 実際 {B[1][1]}（{B[1][1]/B[1][0]:.1%}）')
up=[k for k,v in C.items() if v[1][1] and v[0][0] and v[1][1]/v[1][0] > v[0][1]/v[0][0]]
out.append('カートの割合が午前より上がった広告: '+'・'.join(up))
ge = lambda k,m: 1-sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k))
m = B[1][0]*0.0570; out.append(f'12時〜 カートの見込み（平日の同じ時間 5.7%）{m:.1f} → {B[1][1]}件以上 {ge(B[1][1],m):.0%}')
open('ampm_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
