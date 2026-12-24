# -*- coding: utf-8 -*-
"""12/24 11時台 ユーザー「なんで朝良くなったの？」: 6〜10時台を、来るページの顔ぶれ・同じページの中・端末・すぐ帰った割合・リピートで分ける。"""
import json, math, collections, csv, datetime
D = json.load(open('scripts/daily/ic1224/morning/shop_1105_raw.json'))['data']
for k in D: assert not D[k]['parseErrors'], k
R = lambda k: D[k]['tableData']['rows']
I = lambda r: [int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_completed_checkout'])]
P = lambda k, m: sum(math.exp(-m) * m**i / math.factorial(i) for i in range(k + 1))
out = []; T = '2026-12-24'
three = ['2026-12-21', '2026-12-22', '2026-12-23']
day = {r['day']: I(r) + [float(r['bounce_rate'])] for r in R('br')}
wk = lambda d: datetime.date.fromisoformat(d).weekday() < 5
out.append('① 6〜10時台（来た人｜カート率｜CVR｜すぐ帰った割合）')
for d in sorted(day):
    if d >= '2026-12-10': n, c, b, bo = day[d]; out.append(f"  {d}{'平日' if wk(d) else '休日'}｜{n}｜{c/n:.2%}｜{b/n:.2%}（{b}件）｜{bo:.1%}")
hist = [d for d in day if d < T and wk(d) and d != '2026-11-23' and d != '2026-12-14']
base = [sum(day[d][i] for d in hist) for i in range(3)]
n, c, b, bo = day[T]
cv = sorted(day[d][2] / day[d][0] for d in hist)
out.append(f"  平日{len(hist)}日の合計 カート {base[1]/base[0]:.2%}・CVR {base[2]/base[0]:.2%}・日ごとの幅 {cv[0]:.2%}〜{cv[-1]:.2%}（今日より高い日 {sum(x > b/n for x in cv)}日）｜今日の見込み {n*base[2]/base[0]:.1f} → {b}（この数以上 {1-P(b-1, n*base[2]/base[0]):.0%}）")
allr = [day[d][2] / day[d][0] for d in day if d < T and d != '2026-12-14']
out.append(f"  休日も入れた {len(allr)}日で今日より高い日 {sum(x > b/n for x in allr)}日")
# ページ
pg = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for r in R('lp'):
    q = r['landing_page_path'] or '—'
    for i, v in enumerate(I(r)): pg[r['day']][q][i] += v
prev = collections.defaultdict(lambda: [0, 0, 0]); th = collections.defaultdict(lambda: [0, 0, 0])
for d in pg:
    if d == T: continue
    for q, v in pg[d].items():
        for i in range(3):
            prev[q][i] += v[i]
            if d in three: th[q][i] += v[i]
tot = [sum(v[i] for v in prev.values()) for i in range(3)]
t3 = [sum(v[i] for v in th.values()) for i in range(3)]
rate = lambda q: (prev[q][2] + 30 * tot[2] / tot[0]) / (prev[q][0] + 30) if q in prev else tot[2] / tot[0]
e = sum(v[0] * rate(q) for q, v in pg[T].items()); m = sum(v[0] for v in pg[T].values())
e3 = sum(v[0] * rate(q) for q, v in th.items()) / t3[0]
out.append(f"② 来るページの顔ぶれ: 12/15〜23 のページごとの割合を当てた見込み CVR 今日 {e/m:.2%} ↔ 12/21〜23 {e3:.2%} ＝顔ぶれの分 ×{(e/m)/e3:.2f}｜実際 今日 {b/n:.2%} ↔ 12/21〜23 {t3[2]/t3[0]:.2%}")
out.append('  ページ｜今日 来た人・カート・買った｜12/21〜23｜12/15〜23')
for q, v in sorted(pg[T].items(), key=lambda x: -x[1][0])[:14]: out.append(f"  {q[-60:]}｜{v}｜{th[q]}｜{prev[q]}")
osd = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
for r in R('os'):
    k = '今日' if r['day'] == T else '3日' if r['day'] in three else '前'
    for i, v in enumerate(I(r)): osd[r['session_device_os']][k][i] += v
out.append('③ 端末（今日｜12/21〜23）')
for o, v in sorted(osd.items(), key=lambda x: -x[1]['今日'][0])[:4]: out.append(f"  {o}｜{v['今日']}｜{v['3日']}｜12/15〜20 {v['前']}")
out.append('④ 初めて・リピートの注文（0〜10時台）'); 
for r in R('nr'): out.append(f"  {r['day']} {r['new_or_returning_customer']} {r['orders']}")
out.append('⑤ 今日 6〜10時台の注文の印: ' + '・'.join(f"{r['order_utm_content']} {r['orders']}" for r in R('u') if int(r['orders'])))
out.append('⑥ 今日の時間ごと（来た人/カート/決済画面/買った）: ' + '・'.join(f"{r['hour_of_day']}時 {r['sessions']}/{r['sessions_with_cart_additions']}/{r['sessions_that_reached_checkout']}/{r['sessions_that_completed_checkout']}" for r in R('h')))
out.append('  注文: ' + '・'.join(f"{r['hour_of_day']}時 {r['orders']}" for r in R('o')))
# 深夜が弱かった日・朝の日どうしの続き方（11/02〜12/23・daily_sessions_hour）
H = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
for r in csv.DictReader(open('data/daily/daily_sessions_hour.csv')):
    h = int(r['hour']); z = '夜' if h <= 5 else '朝' if h <= 10 else '後'
    H[r['date']][z][0] += int(r['visits']); H[r['date']][z][1] += int(r['buy'])
ds = [d for d in sorted(H) if d != '2026-12-14']
f = lambda d, z: H[d][z][1] / H[d][z][0]
hi = [d for d in ds if f(d, '朝') >= .04]
q = lambda L, z: sum(H[d][z][1] for d in L) / sum(H[d][z][0] for d in L)
out.append(f"⑦ 朝6〜10時台の CVR が 4% 以上だった日 {len(hi)}/{len(ds)}日: そのあと 11時〜 の CVR {q(hi,'後'):.2%}｜それ以外の日 {q([d for d in ds if d not in hi],'後'):.2%}・日: {' '.join(d[5:] for d in hi)}")
bad = [ds[i+1] for i in range(len(ds)-1) if f(ds[i], '朝') < .02]
out.append(f"  朝が 2% 未満だった日の、次の日の朝 {q(bad,'朝'):.2%}（{len(bad)}日）・朝の CVR の日ごとのばらつき: 実際 {(sum((f(d,'朝')-q(ds,'朝'))**2 for d in ds)/len(ds))**.5:.2%} ↔ 人数だけ {(sum(q(ds,'朝')/H[d]['朝'][0] for d in ds)/len(ds))**.5:.2%}")
open('scripts/daily/ic1224/morning/morning_1224.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(x[:300] for x in out))
