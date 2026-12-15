# -*- coding: utf-8 -*-
"""12/15 15時台 ユーザー「今時点のパフォーマンスの悪さをなげいています」
0〜14時台どうしで、今日と過去3週間（11/24〜12/13・Meta の障害の 12/14 は別に出す）を並べる。
ユーザーの物差し「来訪 × 3% ＝ 注文の目安」も出す。数字は保存したクエリ結果から読む。"""
import json, math, statistics as st
sh = json.load(open('shop_h14_1124_1215_raw.json'))['data']
S = {r['day']: r for r in sh['s']['tableData']['rows']}
O = {r['day']: r for r in sh['o']['tableData']['rows']}
# Meta 時間別（過去は 12/14 朝に保存したもの・今日はいま取ったもの）
def meta_rows(path):
    d = json.load(open(path))
    d = d.get('data', d)
    d = d.get('data', d) if isinstance(d, dict) else d
    txt = d if isinstance(d, str) else d.get('data')
    out = []
    for line in txt.splitlines()[1:]:
        p = [x.strip().strip('"') for x in line.split(',')]
        f = lambda x: 0.0 if x in ('null', '') else float(x)
        out.append((p[0], int(p[1][:2]), f(p[2]), f(p[3]), f(p[4])))
    return out
M = {}
for path in ('../../ic1214/h09/meta_hourly_1123_1214_raw.json', 'meta_hourly_1215_h14_raw.json'):
    for d, h, c, i, k in meta_rows(path):
        if h <= 14:
            a = M.setdefault(d, [0.0, 0.0, 0.0]); a[0] += c; a[1] += i; a[2] += k
def row(d):
    s, o = S[d], O[d]
    ses, cart, done = int(s['sessions']), int(s['sessions_with_cart_additions']), int(s['sessions_that_completed_checkout'])
    n = int(o['orders']); sales = float(o['gross_sales']) + float(o['discounts'])
    sp, imp, clk = M.get(d, [float('nan')] * 3)
    return dict(d=d, ses=ses, cart=cart / ses, n=n, rate=n / ses, sales=sales, spend=sp, roas=sales / sp if sp else float('nan'), cpc=sp / clk if clk else float('nan'), vps=ses / sp * 1000 if sp else float('nan'))
past = [row(d) for d in sorted(S) if '2026-11-24' <= d <= '2026-12-13' and d in M]
t = row('2026-12-15')
out = ['今日 0〜14時台 ↔ 過去の同じ時刻（11/24〜12/13・%d日）' % len(past)]
def rng(key, fmt):
    v = [r[key] for r in past]; low = sum(1 for x in v if x < t[key])
    return f"今日 {fmt.format(t[key])}｜過去 {fmt.format(min(v))}〜{fmt.format(max(v))}・真ん中 {fmt.format(st.median(v))}・今日より低い日 {low}/{len(v)}"
for key, lab, fmt in (('n', '注文', '{:.0f}件'), ('ses', '来訪', '{:,.0f}'), ('spend', '広告費', '{:,.0f}円'), ('rate', '来訪あたりの注文', '{:.2%}'),
                      ('cart', 'カートに入れる割合', '{:.2%}'), ('roas', '売上÷広告費', '{:.2f}'), ('cpc', '1人呼ぶ値段', '{:.0f}円'), ('vps', '広告費1,000円あたりの来訪', '{:.1f}')):
    out.append(f"- {lab}: " + rng(key, fmt))
exp3 = t['ses'] * 0.03
pr = sum(r['n'] for r in past) / sum(r['ses'] for r in past)
expp = t['ses'] * pr
cdf = sum(math.exp(-expp) * expp ** k / math.factorial(k) for k in range(t['n'] + 1))
out.append(f"- 来訪×3% ＝ {exp3:.1f}件 ↔ 実際 {t['n']}件／過去の来訪あたり注文 {pr:.2%} なら {expp:.1f}件・{t['n']}件以下 {cdf:.0%}")
sp_med = st.median(r['spend'] for r in past)
out.append(f"- 広告費は過去の真ん中の {t['spend']/sp_med:.0%}（日予算の合計が 3週間でいちばん小さい日が続いている）")
open('today_h14_1215.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
