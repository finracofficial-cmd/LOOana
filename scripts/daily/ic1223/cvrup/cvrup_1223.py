# -*- coding: utf-8 -*-
"""12/23 18時台 ユーザー「cvrをよりあげるための打ち手を考えて」
着いたページごとの段（12/09〜12/22・Shopify）・口コミの数との並び・打ち手ごとの大きさ（目安）・A/B で見分けられる大きさ"""
import math
# 名前: (来訪, カート, 決済画面, 購入, 口コミ数) … shop の取得（このフォルダの shop_cvrup_raw.json の lp）と同じ数
P={'ナノガラス脱毛パッド':(5584,280,257,134,13),'伸縮ガラスクリーナー':(2726,167,152,98,4),'W固定スマホ車載ホルダー':(2608,154,128,75,5),
'スマートノーズEMS美顔器':(2368,120,96,56,8),'4-in-1マルチクリーナー':(2083,116,93,48,4),'ワイド水切りワイパー':(1189,87,80,49,2),
'快適マジックインソール':(852,64,56,25,4),'2WAY防眩サンバイザー':(782,63,54,31,2),'クリアビューレインガードフィルム':(736,49,45,33,2),
'360°マルチクリップ車載スマホホルダー':(556,31,28,14,2),'ソーラー充電式トランクセンサーライト':(542,25,19,14,2),'高見えレザードアポケット':(387,33,29,22,2),
'油膜除去＆撥水ガラスクリーナー':(322,26,25,19,2)}
out=['■ 着いたページごと（12/09〜12/22 の14日）: ページ｜来訪｜カート率｜カートのあと買った｜CVR｜口コミの数']
for n,(s,c,k,b,r) in sorted(P.items(),key=lambda x:-x[1][3]/x[1][0]):
    out.append(f"  {n}｜{s:,}｜{c/s:.1%}｜{b/c:.0%}｜{b/s:.2%}｜{r}件")
T=[sum(v[i] for v in P.values()) for i in range(4)]
out.append(f"  13ページ合計｜{T[0]:,}｜{T[1]/T[0]:.1%}｜{T[3]/T[1]:.0%}｜{T[3]/T[0]:.2%}")
L=['ナノガラス脱毛パッド','W固定スマホ車載ホルダー','スマートノーズEMS美顔器','4-in-1マルチクリーナー']
ls=sum(P[n][0] for n in L); lb=sum(P[n][3] for n in L)
out.append(f"  低い4ページ: 来訪 {ls:,}（{ls/T[0]:.0%}）・CVR {lb/ls:.2%}｜ほかの9ページ: 来訪 {T[0]-ls:,}・CVR {(T[3]-lb)/(T[0]-ls):.2%}")
# 口コミ数との順位の相関
def rk(x):
    o=sorted(range(len(x)),key=lambda i:x[i]); r=[0]*len(x); i=0
    while i<len(o):
        j=i
        while j+1<len(o) and x[o[j+1]]==x[o[i]]: j+=1
        for k in range(i,j+1): r[o[k]]=(i+j)/2
        i=j+1
    return r
def cor(a,b):
    a,b=rk(a),rk(b); ma=sum(a)/len(a); mb=sum(b)/len(b)
    return sum((x-ma)*(y-mb) for x,y in zip(a,b))/math.sqrt(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))
out.append(f"  口コミの数 ↔ CVR の順位の相関 {cor([v[4] for v in P.values()],[v[3]/v[0] for v in P.values()]):+.2f}（13ページ・商品の違いが混ざる）")
# カートのあと: 上と下
hi=[n for n in P if P[n][3]/P[n][1]>=.6]; lo=[n for n in P if P[n][3]/P[n][1]<.5]
out.append('  カートのあと 60%以上: '+'・'.join(hi)); out.append('  カートのあと 50%未満: '+'・'.join(lo))
# 大きさ（目安）: 1日あたり
GP=3950; day=14
out.append('■ 大きさの目安（1日・1注文の粗利 3,950円で置いた計算）')
c4=sum(P[n][1] for n in L)
out.append(f"  低い4ページの CVR が 2.48%→3.0%: +{(.03*ls-lb)/day:.1f}件・+{(.03*ls-lb)/day*GP:,.0f}円")
low=[n for n in P if P[n][3]/P[n][1]<.52]; lc=sum(P[n][1] for n in low); lbuy=sum(P[n][3] for n in low)
out.append(f"  カートのあとが52%未満の {len(low)}ページ（{'・'.join(low)}）が 60% になれば: +{(.6*lc-lbuy)/day:.1f}件・+{(.6*lc-lbuy)/day*GP:,.0f}円")
def ratio(up,spend): return spend*up
out.append(f"  予算 5,000円を CVR の低い広告（7日の上限92｜呼ぶ値段79＝倍率 {92*1.25/79:.2f}）から 高い広告（油膜 208｜140＝{208*1.25/140:.2f}）へ: +{5000*(208*1.25/140-92*1.25/79):,.0f}円")
# A/B に要る来訪（片側ではなく両側5%・検出力80%）
out.append('■ 半分ずつ見せて比べるとき、何日かかるか（1日の来訪 1,450・店全体）')
for base,nm in ((.058,'カート率 5.8%'),(.029,'CVR 2.9%')):
    for up in (.1,.2,.3):
        n=7.85*2*base*(1-base)/((base*up)**2); out.append(f"  {nm} が {up:.0%} 上がる差: 片方 {n:,.0f}人 → {2*n/1450:.0f}日")
T3=['ナノガラス脱毛パッド','伸縮ガラスクリーナー','W固定スマホ車載ホルダー']
v3=sum(P[n][0] for n in T3)/day; c3=sum(P[n][1] for n in T3)/sum(P[n][0] for n in T3)
for up in (.1,.2,.3):
    n=7.85*2*c3*(1-c3)/((c3*up)**2); out.append(f"  3ページだけ（{'・'.join(T3)}・1日 {v3:.0f}人・カート率 {c3:.1%}）で {up:.0%} の差: 片方 {n:,.0f}人 → {2*n/v3:.0f}日")
g=[(425,27),(154,4),(191,12)]; out.append(f"■ 入口ごと（11/25〜12/22）: Google・Yahoo! の検索 {sum(x[1] for x in g)}/{sum(x[0] for x in g)}＝{sum(x[1] for x in g)/sum(x[0] for x in g):.1%}｜Instagram {(872+124)/(27970+4518):.1%}｜Facebook {(233+110)/(5319+2845):.1%}｜買ったことのある人の注文 92/759＝{92/759:.0%}（12/09〜12/22）")
H=[(39,1,1),(40,3,1),(25,0,0),(15,0,0),(20,2,1),(28,1,0),(42,0,0),(75,3,2),(69,2,0),(83,4,2),(86,3,1),(72,1,0),(88,6,4),(72,3,2),(59,5,3),(64,3,3),(59,3,0),(65,2,1)]
a=[sum(x[i] for x in H[:12]) for i in range(3)]; p=[sum(x[i] for x in H[12:]) for i in range(3)]
out.append(f"■ 今日（18:30 まで・Shopify）: 0〜11時台 来訪 {a[0]}・カート {a[1]/a[0]:.1%}・CVR {a[2]/a[0]:.2%}｜12〜17時台 来訪 {p[0]}・カート {p[1]/p[0]:.1%}・CVR {p[2]/p[0]:.2%}")
open('scripts/daily/ic1223/cvrup/cvrup_1223.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
