# -*- coding: utf-8 -*-
"""12/25 ユーザー「カタログで売れてないやつは除外して効率上げたい」: 前の30日（10/27〜11/25）に売れていなかった商品は、次の30日（11/26〜12/25途中）も売れなかったか"""
import re
P=re.compile(r'^(▼|　)(.+?)｜広告費 ([\d,]+)（.*?）｜売れた (\d+)個｜倍率 (\S+?)｜([+-]?[\d,]+)円')
def rd(f):
    R={}
    for l in open(f,encoding='utf-8'):
        m=P.match(l)
        if m: R[m[2]]=(int(m[3].replace(',','')),int(m[4]),int(m[6].replace(',','').replace('+',''))+int(m[3].replace(',','')))
    return R
a=rd('scripts/daily/ic1225/catalog2/prev_1027_1125.txt'); b=rd('scripts/daily/ic1225/h13/catalog_money_1322.txt')
out=[]
def grp(t,ks):
    ca=sum(a.get(k,(0,0,0))[0] for k in ks); ga=sum(a.get(k,(0,0,0))[2] for k in ks); cb=sum(b.get(k,(0,0,0))[0] for k in ks); gb=sum(b.get(k,(0,0,0))[2] for k in ks); ub=sum(b.get(k,(0,0,0))[1] for k in ks)
    out.append(f"{t}（{len(ks)}商品）｜前 {ca:,}円・{ga/ca if ca else 0:.2f}｜次 {cb:,}円・{ub}個・{gb/cb if cb else 0:.2f}")
big=[k for k in a if a[k][0]>=2000]
bad=[k for k in big if a[k][2]/a[k][0]<1]; good=[k for k in big if a[k][2]/a[k][0]>=1]
grp('前に 1.0 未満（広告費2,000円以上）',bad); grp('前に 1.0 以上',good)
for k in sorted(bad,key=lambda k:-a[k][0]): out.append(f"  {k}｜前 {a[k][0]:,}円 {a[k][1]}個 {a[k][2]/a[k][0]:.2f}｜次 {b.get(k,(0,0,0))[0]:,}円 {b.get(k,(0,0,0))[1]}個 {(b[k][2]/b[k][0] if k in b and b[k][0] else 0):.2f}")
T=[sum(x[0] for x in b.values()),sum(x[2] for x in b.values())]
def cut(t,ks):
    c=sum(b[k][0] for k in ks); g=sum(b[k][2] for k in ks); r=T[1]/T[0]; r2=(T[1]-g)/(T[0]-c)
    out.append(f"{t}: 30日の広告費 {c:,}円（{c/T[0]:.0%}）・売れた {sum(b[k][1] for k in ks)}個・倍率 {g/c:.2f}・{g-c:+,}円｜外したあと {r:.2f} → {r2:.2f}｜その広告費が残りの商品と同じに売れたら 1日 {(c*r2-g)/30:+,.0f}円")
own=['高見えレザードアポケット','ナノガラス脱毛パッド','4-in-1マルチクリーナー','ソーラー充電式トランクセンサーライト','スマートノーズEMS美顔器','ワイド水切りワイパー']
cut('線に当たる2商品（ワイパーリフレッシュツール・伸縮ワックス洗車ブラシ）',['ワイパーリフレッシュツール','伸縮ワックス洗車ブラシ'])
z=[k for k in b if b[k][0]>0 and b[k][1]==0 and k not in own]; cut('自分の広告が無くて0個の商品 '+'・'.join(z),z)
cut('2商品＋0個の商品',sorted(set(z)|{'伸縮ワックス洗車ブラシ'}))
cut('自分の広告もあって 1.0 未満の6商品',own)
cut('全部',sorted(set(z)|{'伸縮ワックス洗車ブラシ'}|set(own)))
x='\n'.join(out); print(x); open('scripts/daily/ic1225/catalog2/holdout_1225.txt','w',encoding='utf-8').write(x+'\n')
