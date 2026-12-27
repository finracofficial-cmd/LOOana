# -*- coding: utf-8 -*-
"""12/28 ユーザー「毎日予算変更してたけど、それで悪化した？最適なスケジュールと見るべき数字は？」
①毎日版の前後 ②予算を変えた回数 ③7日と4日を組み合わせた条件（four_day_1228 と同じ土台・のべ316日）"""
import io, contextlib, csv, collections, datetime
s=open('scripts/daily/o1227/four_day_1228.py',encoding='utf-8').read().split("grp('全部の日'")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(s)
out.append('# 7日を主・4日を補助にした条件')
grp('全部の日',lambda x:True)
grp('下げ 7日1.25未満 かつ 4日1.25未満',lambda x:x[3][7]<1.25 and x[3][4]<1.25)
grp('  7日1.25未満 だが 4日は1.25以上',lambda x:x[3][7]<1.25 and x[3][4]>=1.25)
grp('  7日1.25以上 だが 4日は1.25未満',lambda x:x[3][7]>=1.25 and x[3][4]<1.25)
grp('上げ 7日1.5以上 かつ 4日1.5以上',lambda x:x[3][7]>=1.5 and x[3][4]>=1.5)
grp('  7日1.5以上 だが 4日は1.5未満',lambda x:x[3][7]>=1.5 and x[3][4]<1.5)
# 予算を変えた回数（budget-snapshots・同じ広告セットの額が前の記録と違う日。出稿・停止は除く）
S=collections.OrderedDict()
for r in csv.DictReader(open('data/budget-snapshots.csv',encoding='utf-8-sig')):
    S.setdefault(r['snapshot_date'],{})[(r['campaign'],r['adset'])]=float(r['daily_budget'] or 0)
C=collections.Counter(); prev={}
for k,v in S.items():
    for a,b in v.items():
        if prev.get(a,0)>0 and b>0 and prev[a]!=b: C[k[:10]]+=1
    prev.update(v)
import subprocess,sys
def per(a,b):
    n=(datetime.date.fromisoformat(b)-datetime.date.fromisoformat(a)).days+1
    return sum(c for d,c in C.items() if a<=d<=b),n
for a,b in (('2026-12-02','2026-12-15'),('2026-12-16','2026-12-26')):
    t,n=per(a,b); out.append(f"{a[5:]}〜{b[5:]} 予算を変えた回数 {t}回／{n}日＝1日 {t/n:.1f}回")
open('scripts/daily/o1227/rule_1228.txt','w').write('\n'.join(out)+'\n'); print('\n'.join(out))
