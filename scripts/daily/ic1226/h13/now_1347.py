# -*- coding: utf-8 -*-
"""12/26 13:47 ユーザー「なんで昨日のcvrよくてきょうがふつうになった」: 昨日の朝はどれだけ珍しいか・今日ここまで・来てから買うまでの日数。数字は 13:47 の取得（会話の結果を写したもの・途中）"""
import csv,collections,math
d=collections.defaultdict(dict)
for r in csv.DictReader(open('data/daily/daily_sessions_hour.csv')): d[r['date']][int(r['hour'])]=(int(r['visits']),int(r['cart']),int(r['buy']))
Y=[(45,3,3),(27,2,2),(20,2,0),(18,1,1),(25,3,3),(27,0,0),(53,5,3),(58,4,3),(62,3,2),(82,8,7),(76,4,2),(71,2,2),(92,6,1),(52,5,1),(48,2,1),(48,5,2),(44,2,1),(112,2,2),(46,3,3),(68,4,3),(69,7,5),(82,6,5),(70,7,1),(67,6,3)]
T=[(38,2,1),(39,0,0),(26,1,0),(19,2,1),(17,2,2),(39,2,0),(70,6,5),(82,1,0),(105,6,3),(127,5,3),(101,6,2),(114,2,2),(85,2,2),(78,2,2)]
s=lambda L,a,b:[sum(x[i] for x in L[a:b+1]) for i in range(3)]
ge=lambda k,m:1-sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k))
out=[]; p=lambda x:(out.append(x),print(x))
for n,L,a,b in(('昨日 0〜10',Y,0,10),('昨日 11〜23',Y,11,23),('昨日 0〜13',Y,0,13),('今日 0〜10',T,0,10),('今日 11〜13',T,11,13),('今日 0〜13',T,0,13)):
    v,c,o=s(L,a,b); p(f"{n}: {v}人 カート{c}({c/v:.1%}) 買った{o}({o/v:.2%})")
M=sorted(((sum(x.get(h,(0,0,0))[2] for h in range(11))/max(1,sum(x.get(h,(0,0,0))[0] for h in range(11))),k) for k,x in d.items() if k!='2026-12-14'),reverse=True)
p(f"0〜10時台のCVR 保存 {len(M)}日の上位: "+', '.join(f'{k[5:]} {r:.2%}' for r,k in M[:5]))
# 朝がよかった日の、次の日の朝
K=sorted(d); mor=lambda k:[sum(d[k].get(h,(0,0,0))[i] for h in range(11)) for i in (0,2)]
top=[k for r,k in M[:10]]; nx=[K[K.index(k)+1] for k in top if K.index(k)+1<len(K) and K[K.index(k)+1]!='2026-12-14']
a=[mor(k) for k in nx]; b=[mor(k) for k in K if k!='2026-12-14']
p(f"朝がよかった10日の次の日の朝 CVR {sum(x[1] for x in a)/sum(x[0] for x in a):.2%} ↔ 全部の朝 {sum(x[1] for x in b)/sum(x[0] for x in b):.2%}")
import datetime
HOL={'2026-11-03','2026-11-23'}
W=[k for k in K if k>='2026-11-28' and datetime.date.fromisoformat(k).weekday()>=5]
w=[sum(d[k].get(h,(0,0,0))[i] for k in W for h in range(14)) for i in range(3)]
v,c,o=s(T,0,13); p(f"12月の土日{len(W)}日 0〜13時台 カート{w[1]/w[0]:.1%} CVR{w[2]/w[0]:.2%} → 今日の見込み 買う{v*w[2]/w[0]:.1f}人(実際{o}・以下{1-ge(o+1,v*w[2]/w[0]):.0%}) カート{v*w[1]/w[0]:.1f}(実際{c}・以下{1-ge(c+1,v*w[1]/w[0]):.1%})")
p('前の日までに最初に来ていた人の注文: 昨日 9/58(15.5%) ↔ 12/04〜08 18.8%｜2回目以降のお客さん 昨日 8/59(13.6%) ↔ 12月 11.5%')
C={'4-in-1':(3,None)}
sales=140420-5033
cost=20940*0.43+4*1550+5*877+5*1182+2*3034+4*995+3*1000+2*1214+749
ad=10003+8675+7781+7381+6415+5579+5251+5162+5155+4251+3844+3786+3453+2334+1182+297
p(f"今日 0時〜13:47 24注文 売上{sales:,} 粗利(目安){sales-cost:,.0f} 広告費{ad:,} 倍率{(sales-cost)/ad:.2f} 利益{sales-cost-ad:,.0f}")
imp=2375+1876+4779+2371+1308+2317+564+1650+2225+1728+1989+1026+525+939+377+64; ck=139+90+105+97+40+83+9+52+65+25+52+21+10+18+9+1
p(f"今日 CPM {ad/imp*1000:,.0f} CTR {ck/imp:.2%} 1人 {ad/ck:.0f}円")
open('scripts/daily/ic1226/h13/now_1347.txt','w').write('\n'.join(out)+'\n')
