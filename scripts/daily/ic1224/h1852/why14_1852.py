# 12/24 18:52 ユーザー「腹立つなー何が原因？」: 14時からの弱さを、人数・ガラスクロス・買う割合に分ける
import csv,math,collections,datetime
le=lambda k,m:sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
T={14:(65,2,2,0),15:(48,2,2,2),16:(52,3,2,1),17:(54,3,2,0),18:(54,1,1,1)}   # Shopify 18:52 の取得（18時台は途中）
CL=47                                                                       # うちクリア仕上げガラスクロスのページ（カート0）
W=collections.defaultdict(lambda:[0,0,0,0]); 
for r in csv.DictReader(open('data/daily/daily_sessions_hour.csv')):
    d=r['date']
    if d>='2026-12-01' and datetime.date.fromisoformat(d).weekday()<5 and d!='2026-12-14' and 14<=int(r['hour'])<=18:
        for i,k in enumerate(('visits','cart','checkout','buy')): W[d][i]+=int(r[k])
out=[]; p=lambda s:out.append(s)
t=[sum(v[i] for v in T.values()) for i in range(4)]; w=[sum(x) for x in zip(*W.values())]; n=len(W)
cr,br=w[1]/w[0],w[3]/w[0]
p(f'14時〜18:52: 来た人{t[0]}・カート{t[1]}（{t[1]/t[0]:.1%}）・決済画面{t[2]}・買った{t[3]}（{t[3]/t[0]:.2%}）')
p(f'平日{n}日の14〜18時台: 来た人{w[0]/n:.0f}/日・カート{cr:.1%}・買った{w[3]/n:.1f}/日（{br:.2%}）・カートのあと買った{w[3]/w[1]:.0%} ↔ 今日{t[3]/t[1]:.0%}')
e=w[3]/n; p(f'足りない{e-t[3]:.1f}件 ＝ 人数の分{(w[0]/n-t[0])*br:.1f}・ガラスクロスのページの分{CL*br:.1f}・残り{(t[0]-CL)*br-t[3]:.1f}')
r=t[0]-CL; p(f'ガラスクロスを除く{r}人: カート{t[1]/r:.1%}（見込み{r*cr:.1f}）・CVR{t[3]/r:.2%}・見込み{r*br:.1f}件→{t[3]}件・この数以下{le(t[3],r*br):.0%}')
p(f'込み: 見込み{t[0]*br:.1f}件→{t[3]}件・この数以下{le(t[3],t[0]*br):.0%}')
lo=sum(1 for v in W.values() if v[3]/v[0]<t[3]/t[0]); p(f'今日より低い平日 {lo}/{n}')
open('scripts/daily/ic1224/h1852/why14_1852.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
