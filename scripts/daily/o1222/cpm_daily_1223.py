# -*- coding: utf-8 -*-
"""12/22 19時台 ユーザー「年末でほかで吸われてる・cpmそもそも高い、そのへんどう？」
data/daily/daily_ad_video.csv（広告ごと日ごと・〜12/21）だけで計算。新しい取得なし。
①アカウントの1日ごと: 1,000回見せる値段・1,000回で押す人・1人呼ぶ値段
②同じ広告セットどうし: 11/18〜24 にも出ていた広告セットだけで、その日の表示の割合にそろえた値（基準 11/18〜24 ＝ 100）"""
import csv, collections, os, datetime
D = '/home/user/LOOana/scripts/daily/o1222/'
day = collections.defaultdict(lambda: [0, 0, 0]); cell = collections.defaultdict(lambda: [0, 0, 0])
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv')):
    c, i, k = float(r['cost']), int(r['imp']), int(r['link_clicks'])
    d = day[r['date']]; d[0] += c; d[1] += i; d[2] += k
    x = cell[(r['date'], r['campaign'], r['adset'])]; x[0] += c; x[1] += i; x[2] += k
B0, B1 = '2026-11-18', '2026-11-24'
base = collections.defaultdict(lambda: [0, 0, 0])
for (dt, ca, ads), v in cell.items():
    if B0 <= dt <= B1:
        b = base[(ca, ads)]; b[0] += v[0]; b[1] += v[1]; b[2] += v[2]
base = {k: v for k, v in base.items() if v[1] >= 5000 and v[2] >= 100}
bc = sum(v[0] for v in day_v) if (day_v := [day[d] for d in day if B0 <= d <= B1]) else 0
bi = sum(v[1] for v in day_v); bk = sum(v[2] for v in day_v)
out = [f'基準（アカウント 11/18〜24）: 1,000回見せる値段 {bc/bi*1000:,.0f}円・1,000回で押す人 {bk/bi*1000:.1f}人・1人呼ぶ値段 {bc/bk:.0f}円',
       '日付(曜)｜アカウント 見せる値段・押す人・1人呼ぶ値段｜同じ広告セットどうし（11/18〜24＝100）見せる値段・押す人・1人呼ぶ値段｜本数']
W = '月火水木金土日'; rows = []
d = datetime.date(2026, 12, 1)
while d <= datetime.date(2026, 12, 22):
    s = d.isoformat(); c, i, k = day[s]
    num = den = kk = bk2 = 0; n = 0
    for (dt, ca, ads), v in cell.items():
        if dt == s and (ca, ads) in base and v[1] > 0:
            b = base[(ca, ads)]; num += v[0]; den += v[1] * b[0] / b[1]; kk += v[2]; bk2 += v[1] * b[2] / b[1]; n += 1
    ix_cpm = num / den * 100; ix_ctr = kk / bk2 * 100; ix_cpc = ix_cpm / ix_ctr * 100
    rows.append((s, c / i * 1000, k / i * 1000, c / k, ix_cpm, ix_ctr, ix_cpc))
    out.append(f'{s[5:]}({W[d.weekday()]})｜{c/i*1000:,.0f}円・{k/i*1000:.1f}人・{c/k:.0f}円｜{ix_cpm:.0f}・{ix_ctr:.0f}・{ix_cpc:.0f}｜{n}本')
    d += datetime.timedelta(days=1)
def avg(a, b, j): xs = [r[j] for r in rows if a <= r[0] <= b]; return sum(xs) / len(xs)
for lab, a, b in (('12/01〜12/07', '2026-12-01', '2026-12-07'), ('12/08〜12/11', '2026-12-08', '2026-12-11'), ('12/12〜12/14', '2026-12-12', '2026-12-14'), ('12/15〜12/17', '2026-12-15', '2026-12-17'), ('12/18〜12/20', '2026-12-18', '2026-12-20'), ('12/21〜12/22', '2026-12-21', '2026-12-22')):
    out.append(f'{lab} の平均（同じ広告セットどうし）: 見せる値段 {avg(a,b,4):.0f}・押す人 {avg(a,b,5):.0f}・1人呼ぶ値段 {avg(a,b,6):.0f}｜アカウントの見せる値段 {avg(a,b,1):,.0f}円・1人 {avg(a,b,3):.0f}円')
open(D + 'cpm_daily_1223.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
