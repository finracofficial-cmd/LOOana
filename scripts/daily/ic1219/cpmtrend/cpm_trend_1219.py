# 12/19 11時台 ユーザー「cpmでみろよ。あかうんとたんいであがってる？年末にかけて。通常やすくなるの？こんごは」
# ①アカウントの見せる値段（1,000回）: 週ごと（10/05〜）と日ごと（12/01〜12/18）… o1218/meta_acct_daily_1004_1218.txt
# ②同じ広告セットどうし（11/18〜24 にも出ていた広告セットを、その日の表示の割合にそろえた値・11/18〜24＝100）… data/daily/daily_ad_video.csv
# ③月ごと（アカウント）… data/daily/daily_ad_video.csv（4/1〜）
import csv, collections, datetime
A = {}
for l in open('/home/user/LOOana/scripts/daily/o1218/meta_acct_daily_1004_1218.txt', encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    p = l.strip().split(',')
    A[p[0]] = (float(p[1]), float(p[2]))
cell = collections.defaultdict(lambda: [0.0, 0.0]); mon = collections.defaultdict(lambda: [0.0, 0.0])
for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv', encoding='utf-8')):
    c, i = float(r['cost'] or 0), float(r['imp'] or 0)
    x = cell[(r['date'], r['campaign'], r['adset'])]; x[0] += c; x[1] += i
    m = mon[r['date'][:7]]; m[0] += c; m[1] += i
base = collections.defaultdict(lambda: [0.0, 0.0])
for (d, ca, ad), v in cell.items():
    if '2026-11-18' <= d <= '2026-11-24': b = base[(ca, ad)]; b[0] += v[0]; b[1] += v[1]
base = {k: v for k, v in base.items() if v[1] >= 5000}
def idx(days):
    num = den = 0.0
    for (d, ca, ad), v in cell.items():
        if d in days and (ca, ad) in base and v[1] > 0:
            b = base[(ca, ad)]; num += v[0]; den += v[1] * b[0] / b[1]
    return num / den * 100 if den else None
out = []; P = out.append
P('■ 月ごと（アカウント・1,000回見せる値段）')
for m in sorted(mon):
    if m >= '2026-04': P(f"  {m}｜{mon[m][0]/mon[m][1]*1000:,.0f}円")
P('')
P('■ 週ごと（日〜土）: アカウント｜同じ広告セットどうし（11/18〜24＝100）')
d = datetime.date(2026, 10, 4)
while d <= datetime.date(2026, 12, 13):
    days = [(d + datetime.timedelta(k)).isoformat() for k in range(7)]
    c = sum(A[x][0] for x in days if x in A); i = sum(A[x][1] for x in days if x in A)
    ix = idx(set(days))
    P(f"  {days[0][5:]}〜{days[-1][5:]}｜{c/i*1000:,.0f}円｜{(f'{ix:.0f}') if ix else '—'}")
    d += datetime.timedelta(7)
days = [(datetime.date(2026, 12, 14) + datetime.timedelta(k)).isoformat() for k in range(5)]
c = sum(A[x][0] for x in days); i = sum(A[x][1] for x in days)
P(f"  12-14〜12-18（5日）｜{c/i*1000:,.0f}円｜{idx(set(days)):.0f}")
P('')
P('■ 日ごと（12/01〜12/18）: アカウント｜同じ広告セットどうし')
W = '月火水木金土日'
d = datetime.date(2026, 12, 1)
while d <= datetime.date(2026, 12, 18):
    s = d.isoformat(); c, i = A[s]
    P(f"  {s[5:]}({W[d.weekday()]})｜{c/i*1000:,.0f}円｜{idx({s}):.0f}")
    d += datetime.timedelta(1)
open('cpm_trend_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
