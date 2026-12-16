# -*- coding: utf-8 -*-
"""12/16 10時台 ユーザー「昨日は良かったのに？cvrの上昇は少なくともあったのに今日は低い悪いなぜ？」
0〜9時台どうしで、今日と過去3週間（11/25〜12/13・Meta の障害の 12/14 は除く）・昨日 12/15 を並べる。
数字は保存したクエリ結果（shop_h09_1125_1216_raw.json・meta_hourly_1125_1216_raw.json）から読む。"""
import json, math, statistics as st
sh = json.load(open('shop_h09_1125_1216_raw.json'))['data']
S = {r['day']: r for r in sh['s']['tableData']['rows']}
O = {r['day']: r for r in sh['o']['tableData']['rows']}
H = sh['h']['tableData']['rows']
txt = json.load(open('meta_hourly_1125_1216_raw.json'))['data']['data']
M = {}
for line in txt.splitlines()[1:]:
    p = [x.strip().strip('"') for x in line.strip().split(',')]
    f = lambda x: 0.0 if x in ('null', '') else float(x)
    d, h = p[0], int(p[1][:2])
    if h <= 9:
        a = M.setdefault(d, [0.0, 0.0, 0.0]); a[0] += f(p[2]); a[1] += f(p[3]); a[2] += f(p[4])
def row(d):
    s, o = S[d], O[d]
    ses, cart, chk, done = (int(s[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout'))
    n = int(o['orders']); sales = float(o['gross_sales']) + float(o['discounts'])
    sp, imp, clk = M[d]
    return dict(d=d, ses=ses, cart=cart / ses, chk=chk, done=done, comp=done / chk if chk else float('nan'), n=n, rate=n / ses, ocl=n / clk,
                sales=sales, aov=sales / n if n else 0, spend=sp, roas=sales / sp, cpm=sp / imp * 1000, ctr=clk / imp, cpc=sp / clk, vps=ses / sp * 1000, clk=clk)
past = [row(d) for d in sorted(S) if '2026-11-25' <= d <= '2026-12-13']
t, y = row('2026-12-16'), row('2026-12-15')
out = ['■ 0〜9時台 今日 12/16 ↔ 昨日 12/15 ↔ 過去19日（11/25〜12/13）']
def rng(key, fmt):
    v = [r[key] for r in past]; low = sum(1 for x in v if x < t[key])
    return f"今日 {fmt.format(t[key])}｜昨日 {fmt.format(y[key])}｜過去 {fmt.format(min(v))}〜{fmt.format(max(v))}・真ん中 {fmt.format(st.median(v))}・今日より低い日 {low}/{len(v)}"
for key, lab, fmt in (('n', '注文', '{:.0f}件'), ('ses', '来訪', '{:,.0f}'), ('spend', '広告費', '{:,.0f}円'), ('clk', 'リンククリック', '{:,.0f}'),
                      ('rate', '来訪あたりの注文', '{:.2%}'), ('ocl', 'クリックあたりの注文', '{:.2%}'), ('cart', 'カートに入れる割合', '{:.2%}'),
                      ('comp', '決済画面からの完了', '{:.0%}'), ('aov', '1注文の売上', '{:,.0f}円'), ('roas', '売上÷広告費', '{:.2f}'),
                      ('cpm', '1,000回見せる値段', '{:,.0f}円'), ('ctr', 'クリック率', '{:.2%}'), ('cpc', '1人呼ぶ値段', '{:.0f}円'), ('vps', '広告費1,000円あたりの来訪', '{:.1f}')):
    out.append(f"- {lab}: " + rng(key, fmt))
pr = sum(r['n'] for r in past) / sum(r['ses'] for r in past)
def pcdf(k, lam): return sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k + 1))
for lab, r in (('今日', t), ('昨日', y)):
    e3, ep = r['ses'] * 0.03, r['ses'] * pr
    out.append(f"- {lab}: 来訪×3% ＝ {e3:.1f}件／過去の来訪あたり注文 {pr:.2%} なら {ep:.1f}件 ↔ 実際 {r['n']}件・この数以下 {pcdf(r['n'], ep):.0%}")
pc = sum(r['n'] for r in past) / sum(r['clk'] for r in past)
for lab, r in (('今日', t), ('昨日', y)):
    ep = r['clk'] * pc
    out.append(f"- {lab}: クリック {r['clk']:.0f} × 過去のクリックあたり注文 {pc:.2%} ＝ {ep:.1f}件 ↔ 実際 {r['n']}件・この数以下 {pcdf(r['n'], ep):.0%}")
cr = sum(r['cart'] * r['ses'] for r in past) / sum(r['ses'] for r in past)
k = round(t['cart'] * t['ses'])
out.append(f"- カート: 今日 {k}/{t['ses']}・過去の割合 {cr:.2%} なら {t['ses']*cr:.1f} → {k}以下 {pcdf(k, t['ses']*cr):.1%}")
out.append('\n■ 今日の時間ごと（来訪・カート・決済画面・完了）')
for r in H:
    out.append(f"  {int(r['hour_of_day']):>2}時台 来訪 {r['sessions']:>3}・カート {r['sessions_with_cart_additions']}・決済画面 {r['sessions_that_reached_checkout']}・完了 {r['sessions_that_completed_checkout']}")
open('today_h09_1216.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
