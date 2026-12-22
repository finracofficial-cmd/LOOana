# -*- coding: utf-8 -*-
# 12/22 16時台: ①今日の少なさを「人数」と「買う割合」に分ける ②残りの時間（16〜23時台）はふだん何件か・昼までが悪かった日はどうだったか ③若い広告セットに足した広告の取り分
import json, collections, csv, statistics as st
S=json.load(open('shop_h15_raw.json'))['data']; T='2026-12-22'; out=[]; P=out.append
n=collections.defaultdict(lambda:[0,0]); o=collections.defaultdict(lambda:[0,0])
for r in S['sh']['tableData']['rows']: n[r['day']][int(r['hour_of_day'])>15]+=int(r['sessions'])
for r in S['oh']['tableData']['rows']: o[r['day']][int(r['hour_of_day'])>15]+=int(r['orders'])
D=[d for d in sorted(n) if d<T and d!='2026-12-14']
an=sum(n[d][0] for d in D)/len(D); ao=sum(o[d][0] for d in D)/len(D); r0=ao/an
P(f"0〜15時台 平均: 来訪 {an:.0f}・注文 {ao:.1f}・{100*r0:.2f}件/100人 → 今日 {n[T][0]}・{o[T][0]}")
r1=o[T][0]/n[T][0]; P(f"  差 {o[T][0]-ao:+.1f}件 ＝ 人数の分 {(n[T][0]-an)*(r0+r1)/2:+.1f}・買う割合の分 {(r1-r0)*(n[T][0]+an)/2:+.1f}")
L=[d for d in D if d>='2026-12-15']
P(f"16〜23時台: 20日の平均 来訪 {sum(n[d][1] for d in D)/len(D):.0f}・注文 {sum(o[d][1] for d in D)/len(D):.1f}件（{100*sum(o[d][1] for d in D)/sum(n[d][1] for d in D):.2f}件/100人）｜直近7日 来訪 {sum(n[d][1] for d in L)/len(L):.0f}・注文 {sum(o[d][1] for d in L)/len(L):.1f}件")
for d in D: pass
bad=sorted(D,key=lambda d:o[d][0]/n[d][0])[:6]
P('  昼までの買う割合が低かった6日の、そのあと: '+'｜'.join(f"{d[5:]} {100*o[d][0]/n[d][0]:.1f}→{100*o[d][1]/n[d][1]:.1f}件/100人（注文 {o[d][1]}）" for d in bad)+f"｜合わせて {100*sum(o[d][1] for d in bad)/sum(n[d][1] for d in bad):.2f}件/100人")
C=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0]))
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv')):
    if r['adset'] in ('高見えレザードアポケットv2','快適マジックインソール v4-2') and r['date']>='2026-12-19':
        a=C[r['adset']][r['ad']]; a[0]+=float(r['cost']); a[1]+=float(r['link_clicks'])
for s in C:
    t=sum(v[0] for v in C[s].values()); P(f"{s} 12/19〜21 の取り分: "+'｜'.join(f"広告{k} {v[0]/t:.0%}（{v[1]:.0f}クリック）" for k,v in sorted(C[s].items())))
open('rest_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
