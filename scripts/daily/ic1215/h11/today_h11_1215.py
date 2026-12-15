# -*- coding: utf-8 -*-
"""12/15 12時台 ユーザー「いまのパフォーマンスがくそわるい。そのうえでなにをするべき？」
今日 0〜11時台 を、過去21日（11/24〜12/14）の同じ時刻までと並べる。数字は raw から読むだけ（手で書かない）。
12/14 は 13時台からの Meta の障害の日だが、0〜11時台は影響の前なので比べる日に入れる。"""
import json, math, datetime, statistics as st, collections

T, H1 = '2026-12-15', 11
def jst(h):
    return datetime.datetime.strptime(h, '%Y-%m-%dT%H:%M:%SZ') + datetime.timedelta(hours=9)

S = json.load(open('shop_hourly_1124_1215_raw.json', encoding='utf-8'))['data']
D = collections.defaultdict(lambda: collections.Counter())
for r in S['s']['tableData']['rows']:
    t = jst(r['hour'])
    if t.hour <= H1:
        d = t.strftime('%Y-%m-%d')
        D[d]['ses'] += int(r['sessions']); D[d]['cart'] += int(r['sessions_with_cart_additions'])
        D[d]['chk'] += int(r['sessions_that_reached_checkout']); D[d]['done'] += int(r['sessions_that_completed_checkout'])
for r in S['o']['tableData']['rows']:
    t = jst(r['hour'])
    if t.hour <= H1:
        d = t.strftime('%Y-%m-%d')
        D[d]['ord'] += int(r['orders']); D[d]['sales'] += float(r['gross_sales']) - float(r['discounts'])

M = json.load(open('meta_hourly_1124_1215_raw.json', encoding='utf-8'))['data']['data'].splitlines()[1:]
f = lambda s: 0.0 if s in ('null', '') else float(s)
for line in M:
    p = line.strip().split(',')
    d, hr = p[0], int(p[1].strip('"')[:2])
    if hr <= H1:
        D[d]['cost'] += f(p[2]); D[d]['imp'] += f(p[3]); D[d]['clk'] += f(p[4])

days = sorted(d for d in D if '2026-11-24' <= d < T)
assert len(days) == 21, days

def row(d):
    x = D[d]
    return dict(ord=x['ord'], ses=x['ses'], cost=x['cost'], roas=x['sales'] / x['cost'],
                cpc=x['cost'] / x['clk'], ctr=x['clk'] / x['imp'] * 100, cpm=x['cost'] / x['imp'] * 1000,
                cart=x['cart'] / x['ses'] * 100, done=x['done'] / x['chk'] * 100 if x['chk'] else 0,
                cvr=x['ord'] / x['ses'] * 100, aov=x['sales'] / x['ord'] if x['ord'] else 0)
P = {d: row(d) for d in days}; N = row(T)

def cdf_le(k, lam):
    return sum(math.exp(-lam + i * math.log(lam) - math.lgamma(i + 1)) for i in range(k + 1))

out = [f"今日 {T} の 0〜{H1}時台 ↔ 過去21日（{days[0]}〜{days[-1]}）の同じ時刻まで", ""]
lab = [('ord', '注文', '{:.0f}'), ('ses', '来訪', '{:.0f}'), ('cost', '広告費', '{:,.0f}'), ('roas', '売上÷広告費', '{:.2f}'),
       ('cpc', '1人呼ぶ値段', '{:.0f}円'), ('ctr', 'クリック率', '{:.2f}%'), ('cpm', '1,000回見せる値段', '{:,.0f}'),
       ('cart', 'カートに入れる割合', '{:.2f}%'), ('done', '決済画面からの完了', '{:.1f}%'), ('cvr', '来訪あたり購入', '{:.2f}%'),
       ('aov', '1注文の売上', '{:,.0f}')]
for k, n, fm in lab:
    v = [P[d][k] for d in days]
    low = sum(1 for x in v if x < N[k])
    out.append(f"{n}: 今日 {fm.format(N[k])}｜21日 {fm.format(min(v))}〜{fm.format(max(v))}・真ん中 {fm.format(st.median(v))}・今日より低い日 {low}/21")

rate_ses = sum(D[d]['ord'] for d in days) / sum(D[d]['ses'] for d in days)
rate_cost = sum(D[d]['ord'] for d in days) / sum(D[d]['cost'] for d in days)
lam1, lam2 = N['ses'] * rate_ses, N['cost'] * rate_cost
out += ['', f"来訪×3% ＝ {N['ses'] * 0.03:.1f}件",
        f"来訪からの見込み（21日の割合 {rate_ses:.2%}）{lam1:.1f}件 → 実際 {N['ord']}件・この数以下 {cdf_le(N['ord'], lam1):.0%}",
        f"広告費からの見込み {lam2:.1f}件 → 実際 {N['ord']}件・この数以下 {cdf_le(N['ord'], lam2):.0%}"]
out.append('')
out.append('日ごと（0〜%d時台）: 日付 注文 来訪 広告費 売上÷広告費 1人呼ぶ値段 カート%%' % H1)
for d in days + [T]:
    r = P.get(d, N)
    out.append(f"  {d} {r['ord']:3.0f} {r['ses']:5.0f} {r['cost']:8,.0f} {r['roas']:.2f} {r['cpc']:4.0f} {r['cart']:.1f}")
open('today_h11_1215.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
