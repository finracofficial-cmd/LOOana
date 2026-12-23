# -*- coding: utf-8 -*-
"""12/23 17:34 ユーザー「今時点のパフォーマンスも分析して…午後からのパフォーマンスは普通になったのか」
来訪・カート・購入（sessions）と注文、Meta を 0〜11時台／12〜16時台 で、平日（12/01〜12/22・12/14 除く15日）の同じ時間と比べる。途中の数字。"""
import json,csv,collections,re,math,datetime
out=[];P=out.append
D=json.load(open('shop_1734_raw.json'))['data']
SS={}
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_sessions_hour.csv')): SS[(r['date'],int(r['hour']))]=[int(r[k]) for k in ('visits','cart','checkout','buy')]
for r in D['sh']['tableData']['rows']:
    if r['day']=='2026-12-23': SS[(r['day'],int(r['hour_of_day']))]=[int(r[k]) for k in ('sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout')]
O={(r['day'],int(r['hour_of_day'])):(int(r['orders']),float(r['gross_sales'])+float(r['discounts'])) for r in D['oh']['tableData']['rows'] if r['day']}
M={}
for f in ('../h16b/meta_hour_1201_1223_raw.json','meta_hour_1734_raw.json'):
    for l in json.load(open(f))['data']['data'].split('\n')[1:]:
        m=re.match(r'\s*(\d{4}-\d\d-\d\d),"(\d\d):[^"]*",(\S+)',l)
        if m: M[(m[1],int(m[2]))]=[0 if x=='null' else float(x) for x in m[3].split(',')][:3]
WD=[f'2026-12-{d:02d}' for d in range(1,23) if d!=14 and datetime.date(2026,12,d).weekday()<5]; T='2026-12-23'
le=lambda k,m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(k+1))
def bl(ds,hs):
    s=[sum(SS.get((d,h),[0]*4)[i] for d in ds for h in hs) for i in range(4)]
    o=[sum(O.get((d,h),(0,0))[i] for d in ds for h in hs) for i in range(2)]
    m=[sum(M.get((d,h),[0]*3)[i] for d in ds for h in hs) for i in range(3)]
    return s,o,m
P(f'比べる平日 {len(WD)}日: '+' '.join(d[5:] for d in WD))
for lb,hs in (('0〜11時台',range(12)),('12〜16時台',range(12,17)),('0〜16時台',range(17))):
    b,bo,bm=bl(WD,hs); t,to,tm=bl([T],hs); n=len(WD)
    P(f'■ {lb}')
    P(f'  来訪 {t[0]}（平日 {b[0]/n:.0f}）｜カートに入れる割合 {t[1]/t[0]:.2%}（{b[1]/b[0]:.2%}・見込み {t[0]*b[1]/b[0]:.1f}件 → {t[1]}件・この数以下 {le(t[1],t[0]*b[1]/b[0]):.1%}）｜カートのあと買う割合 {t[3]/t[1]:.0%}（{b[3]/b[1]:.0%}）')
    e=t[0]*b[3]/b[0]; P(f'  買う割合（来訪あたり）{t[3]/t[0]:.2%}（{b[3]/b[0]:.2%}・見込み {e:.1f} → {t[3]}・この数以下 {le(t[3],e):.0%}・以上 {1-le(t[3]-1,e) if t[3] else 1:.0%}）')
    e=t[0]*bo[0]/b[0]; P(f'  注文 {to[0]}件（平日 {bo[0]/n:.1f}件/日・来訪からの見込み {e:.1f}・この数以下 {le(to[0],e):.0%}・以上 {1-le(to[0]-1,e):.0%}）｜1注文の売上 {to[1]/to[0]:,.0f}円（{bo[1]/bo[0]:,.0f}）')
    P(f'  広告費 {tm[0]:,.0f}（{bm[0]/n:,.0f}）｜CPM {1000*tm[0]/tm[1]:,.0f}円（{1000*bm[0]/bm[1]:,.0f}）｜1,000回で押す人 {1000*tm[2]/tm[1]:.1f}人（{1000*bm[2]/bm[1]:.1f}）｜1人呼ぶ値段 {tm[0]/tm[2]:.0f}円（{bm[0]/bm[2]:.0f}）｜1件売る広告費 {tm[0]/to[0]:,.0f}円（{bm[0]/bo[0]:,.0f}）｜売上÷広告費 {to[1]/tm[0]:.2f}（{bo[1]/bm[0]:.2f}）')
    r=sorted(bl([d],hs)[0][3]/bl([d],hs)[0][0] for d in WD); P(f'  平日15日の買う割合 {r[0]:.2%}〜{r[-1]:.2%}・今日より低い日 {sum(x<t[3]/t[0] for x in r)}/{n}')
P('■ 今日の時間ごと: 時｜来訪｜カート｜買った｜注文')
for h in range(18): P(f"  {h}時｜{SS[(T,h)][0]}｜{SS[(T,h)][1]}｜{SS[(T,h)][3]}｜{O.get((T,h),(0,0))[0]}")
s=[sum(SS[(T,h)][i] for h in range(12,18)) for i in range(4)]; P(f'12時〜17:34 の通し: 来訪 {s[0]}・カート {s[1]}（{s[1]/s[0]:.1%}）・買った {s[3]}（{s[3]/s[0]:.2%}）・注文 {sum(O.get((T,h),(0,0))[0] for h in range(12,18))}')
P('■ 12時からの着いたページ（来訪10以上）')
for r in D['lp']['tableData']['rows']:
    if int(r['sessions'])>=10: P('  '+(r['landing_page_path'] or '-')[:70]+f"｜{r['sessions']}｜{r['sessions_with_cart_additions']}｜{r['sessions_that_completed_checkout']}")
open('pm_1734.txt','w',encoding='utf-8').write('\n'.join(out)+'\n');print('\n'.join(out))
