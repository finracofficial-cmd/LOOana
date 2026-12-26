# -*- coding: utf-8 -*-
"""12/26 22時台 ユーザー「学習を安定させる必要ある。そのために予算を頻繁に動かすのは良くないってこと？」
広告セット×日（11/04〜12/24・12/14 除く・クリック40以上）で、予算を変えてから何日目かごとに、来た人の買う割合（印つきの注文÷クリック）が
その広告セットのふだん（前後14日・その日を除く）の何倍か、日ごとのばらつき（偶然だけなら1.0）、1人呼ぶ値段の比を比べる。保存済みファイルだけ"""
import csv,collections,datetime,math,re
D=datetime.date.fromisoformat
AL={'52575817432012':('W固定スマホ車載ホルダー','W固定スマホ車載ホルダー'),'52575817434812':('W固定スマホ車載ホルダー','W固定スマホ車載ホルダー'),
'52585522589612':('伸縮ガラスクリーナー','伸縮ガラスクリーナー'),'52585522590812':('伸縮ガラスクリーナー','伸縮ガラスクリーナー')}
C=collections.defaultdict(lambda:[0,0]); A={}
for r in csv.DictReader(open('data/daily/daily_ad_video.csv')):
    if r['date']<'2026-10-20': continue
    k=(r['campaign'],r['adset']); A[r['ad_id']]=k
    c=C[(k,r['date'])]; c[0]+=float(r['cost']); c[1]+=float(r['link_clicks'] or 0)
O=collections.Counter()
for r in csv.DictReader(open('data/daily/daily_utm_content.csv')):
    k=A.get(r['utm_content']) or AL.get(r['utm_content'])
    if k: O[(k,r['date'])]+=int(float(r['orders']))
B=collections.defaultdict(dict)
for r in csv.DictReader(open('data/budget-snapshots.csv')): B[r['snapshot_date']][(r['campaign'],r['adset'])]=float(r['daily_budget'] or 0)
def bud(k,d):
    v=None
    for s in sorted(B):
        if s[:10]<=d and k in B[s]: v=B[s][k]
    return v
def fin(k,d):   # その日の最後の額
    return bud(k,d)
days=[(D('2026-11-04')+datetime.timedelta(i)).isoformat() for i in range(51)]
keys={k for (k,d) in C if 'カタログ' not in k[0]}
G=collections.defaultdict(lambda:[0,0,0.0,0.0,0,0.0,0.0]); up=collections.defaultdict(lambda:[0,0,0.0])
seen=set()
for k in keys:
    last=None; prev=None; start=min(d for (kk,d) in C if kk==k)
    for d in days:
        b=fin(k,d)
        if prev is not None and b is not None and b!=prev and b>0 and prev>0: last=(d,b/prev)
        if b: prev=b
        if d=='2026-12-14' or (k,d) not in C or C[(k,d)][1]<40 or last is None: continue
        if (D(d)-D(start)).days<4: continue
        seen.add(k)
        near=[(D(d)+datetime.timedelta(i)).isoformat() for i in range(-14,15) if i]
        oc=sum(C[(k,x)][1] for x in near if (k,x) in C and x>='2026-10-30' and x!='2026-12-14'); oo=sum(O[(k,x)] for x in near if x>='2026-10-30' and x!='2026-12-14')
        cs=sum(C[(k,x)][0] for x in near if (k,x) in C and x!='2026-12-14')
        if oo<8: continue
        n=(D(d)-D(last[0])).days; g='変えた日と翌日' if n<=1 else '2〜3日後' if n<=3 else '4日以上そのまま'
        cost,cl=C[(k,d)]; e=cl*oo/oc; o=O[(k,d)]
        x=G[g]; x[0]+=1; x[1]+=o; x[2]+=e; x[3]+=(o-e)**2/e; x[4]+=cost; x[5]+=cl*cs/oc if cs else 0
        if n<=1:
            u=up['上げ' if last[1]>1 else '下げ']; u[0]+=1; u[1]+=o; u[2]+=e
out=['広告セット %d本・11/04〜12/24'%len(seen),'予算を変えてから｜のべ日数｜注文 実際 ÷ ふだんの割合の見込み｜日ごとのばらつき（偶然だけ=1.0）｜1人呼ぶ値段（ふだん比）']
for g in ('変えた日と翌日','2〜3日後','4日以上そのまま'):
    n,o,e,x2,c,ce,_=G[g]
    out.append(f"{g}｜{n}日｜{o} ÷ {e:.0f} ＝ {o/e:.2f}倍（±{2/math.sqrt(e):.2f}）｜{math.sqrt(x2/n):.2f}｜×{c/ce:.2f}")
for g,(n,o,e) in up.items(): out.append(f"  変えた日と翌日のうち {g}｜{n}日｜{o/e:.2f}倍（±{2/math.sqrt(e):.2f}）")
open('scripts/daily/ic1226/who/budget_stab_2215.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
