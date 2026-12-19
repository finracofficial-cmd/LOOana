# 12/19 11時台 ユーザー「なんでcpmたかいのかな？年末だから？最近出したcpmたかいのいや！」
# 4/1 以降に出した広告（最初の配信日が 4/2 以降）の最初の3日の見せる値段を、①同じ日のほかの広告の見せる値段と比べた比（出し始めの上乗せ）
# ②出した月ごとの絶対値、③その月の店全体の見せる値段、で並べる（data/daily/daily_ad_video.csv だけ・新しい取得なし）
import csv, collections, statistics as st
R = [r for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv', encoding='utf-8'))]
f = lambda x: float(x) if x not in ('', 'null', None) else 0.0
day_tot = collections.defaultdict(lambda: [0.0, 0.0])
first = {}
by_ad = collections.defaultdict(dict)
for r in R:
    c, i = f(r['cost']), f(r['imp'])
    day_tot[r['date']][0] += c; day_tot[r['date']][1] += i
    if i > 0:
        by_ad[r['ad_id']][r['date']] = (c, i, r['campaign'])
        first[r['ad_id']] = min(first.get(r['ad_id'], r['date']), r['date'])
mon = collections.defaultdict(list)
mon_abs = collections.defaultdict(lambda: [0.0, 0.0])
rows = []
for aid, d0 in first.items():
    if d0 < '2026-04-02': continue
    ds = sorted(by_ad[aid])[:3]
    c = sum(by_ad[aid][d][0] for d in ds); i = sum(by_ad[aid][d][1] for d in ds)
    if i < 300: continue
    oc = sum(day_tot[d][0] - by_ad[aid][d][0] for d in ds); oi = sum(day_tot[d][1] - by_ad[aid][d][1] for d in ds)
    ratio = (c / i) / (oc / oi)
    m = d0[:7]
    mon[m].append(ratio); mon_abs[m][0] += c; mon_abs[m][1] += i
    rows.append((d0, by_ad[aid][ds[0]][2], c / i * 1000, ratio))
acct = collections.defaultdict(lambda: [0.0, 0.0])
for d, (c, i) in day_tot.items(): acct[d[:7]][0] += c; acct[d[:7]][1] += i
out = ['出した月｜本数｜最初の3日の見せる値段（1,000回）｜同じ日のほかの広告との比（真ん中・上から4分の1）｜その月の店全体の見せる値段']
for m in sorted(mon):
    v = sorted(mon[m]); q3 = v[int(len(v) * 0.75)] if len(v) > 1 else v[0]
    out.append(f"  {m}｜{len(v)}本｜{mon_abs[m][0]/mon_abs[m][1]*1000:,.0f}円｜×{st.median(v):.2f}・×{q3:.2f}｜{acct[m][0]/acct[m][1]*1000:,.0f}円")
out.append('')
out.append('12月に出した広告（最初の3日・表示300回以上）: 出した日｜キャンペーン｜見せる値段｜同じ日のほかの広告との比')
for d0, c, cpm, r in sorted(rows):
    if d0 >= '2026-12-01': out.append(f"  {d0}｜{c}｜{cpm:,.0f}円｜×{r:.2f}")
open('newcpm_month_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
