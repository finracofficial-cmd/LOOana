# 12/24 17:57 ユーザー「夜になるとcvrさがりつつあるなー」: 時間帯ごとのCVRと、カタログ全部（テスト）→ クリア仕上げガラスクロスの来訪
import json,csv,math,collections,datetime
D='/home/user/LOOana/scripts/daily/ic1224/h18/'
load=lambda f:(lambda x:x.get('data',x))(json.load(open(D+f)))
le=lambda k,m:sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
S=load('shop_1757_raw.json'); C=load('shop_cloth_raw.json')
R=lambda a:a['tableData']['rows']
out=[]; p=lambda *a:out.append(' '.join(map(str,a)))
V=['sessions','sessions_with_cart_additions','sessions_that_reached_checkout','sessions_that_completed_checkout']
H={int(r['hour_of_day']):[int(r[v]) for v in V] for r in R(S['h']) if 'day' not in r or r['day'].startswith('2026-12-24')}
# 12月の平日（12/14 除く）
W=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0,0,0]))
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_sessions_hour.csv')):
    d=r['date']
    if d>='2026-12-01' and datetime.date.fromisoformat(d).weekday()<5 and d!='2026-12-14':
        W[d][int(r['hour'])]=[int(r[k]) for k in ('visits','cart','checkout','buy')]
def s(h,a,b): return [sum(h[x][i] for x in range(a,b+1) if x in h) for i in range(4)]
for a,b in ((0,5),(6,12),(13,17),(14,17),(0,17)):
    t=s(H,a,b); w=[sum(x) for x in zip(*[s(W[d],a,b) for d in W])]
    e=t[0]*w[3]/w[0]; ec=t[0]*w[1]/w[0]
    lo=sum(1 for d in W if s(W[d],a,b)[3]/s(W[d],a,b)[0]<t[3]/t[0])
    p(f'{a}〜{b}時台: 来た人{t[0]}・カート{t[1]}({t[1]/t[0]:.1%})・買った{t[3]}({t[3]/t[0]:.2%})｜平日{len(W)}日 カート{w[1]/w[0]:.1%}・CVR{w[3]/w[0]:.2%}・来た人{w[0]/len(W):.0f}/日｜見込み{e:.1f}件・この数以下{le(t[3],e):.0%}｜カート見込み{ec:.1f}・以下{le(t[1],ec):.0%}｜今日より低い日{lo}/{len(W)}')
cl={r['day'][:10]:[int(r['sessions']),int(r['sessions_with_cart_additions']),int(r['sessions_that_completed_checkout'])] for r in R(C['cld'])}
ca={r['day'][:10]:[int(r['sessions']),int(r['sessions_with_cart_additions']),int(r['sessions_that_completed_checkout'])] for r in R(C['catb'])}
clh={int(r['hour_of_day']):int(r['sessions']) for r in R(C['clh'])}
a=s(H,0,17); b=s(H,14,17); n=sum(clh.values()); nb=sum(clh.get(h,0) for h in range(14,18))
p('ガラスクロスの来訪 今日',n,'(14〜17時台',nb,')','除いたCVR 0〜17時台',f'{a[3]/(a[0]-n):.2%}（込み {a[3]/a[0]:.2%}）','14〜17時台',f'{b[3]/(b[0]-nb):.2%}（込み {b[3]/b[0]:.2%}）')
k=[d for d in sorted(ca) if d in cl]
def tot(x,ds): return [sum(x[d][i] for d in ds) for i in range(3)]
for nm,ds in (('12/10〜12/22',[d for d in k if d<='2026-12-22']),('12/23〜12/24',[d for d in k if d>='2026-12-23']),('全部',k)):
    c=tot(cl,ds); t=tot(ca,ds); o=[t[i]-c[i] for i in range(3)]
    p(nm,'クロスのページ',c,f'{c[2]/c[0]:.2%}','カタログのほかのページ（目安・クロスは全部カタログとみなす）',o,f'{o[2]/o[0]:.2%}','クロスの割合',f'{c[0]/t[0]:.0%}')
m=[l for l in load('meta_ad_raw.json')['data'].splitlines() if '6966272711208' in l][0].strip(); p(m)
sp=collections.defaultdict(lambda:[0,0,0])
import re
for l in load('meta_hourly_raw.json')['data'].splitlines()[1:]:
    q=re.match(r'\s*(\S+?),"(\d\d):.*?",(\S+)',l); d,h,v=q.groups(); v=[0 if x=='null' else float(x) for x in v.split(',')]
    for g,(x,y) in {'昼まで':(0,12),'13〜16':(13,16)}.items():
        if x<=int(h)<=y:
            for i in range(3): sp[(d,g)][i]+=v[i]
for d in ('2026-12-15','2026-12-16','2026-12-17','2026-12-18','2026-12-21','2026-12-22','2026-12-23','2026-12-24'):
    p(d,' '.join(f'{g} CPM{sp[(d,g)][0]/sp[(d,g)][1]*1000:.0f} CTR{sp[(d,g)][2]/sp[(d,g)][1]:.2%} 1人{sp[(d,g)][0]/sp[(d,g)][2]:.0f}円' for g in ('昼まで','13〜16')))
open(D+'eve_1757.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
