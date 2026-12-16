# -*- coding: utf-8 -*-
"""12/16 18時台 ユーザー「昼過ぎからパフォーマンス急降下してるなぜだる？」
今日の時間ごとを出し、13〜17時台どうし・0〜12時台どうしで、今日と過去19日（11/25〜12/13）・昨日 12/15 を並べる。
12/14 は Meta の障害（13〜18時台）で除く。数字は保存したクエリ結果（shop_dayhour_1125_1216_raw.json・meta_hourly_1125_1216_raw.json）から読む。"""
import json, math, statistics as st, collections
sh = json.load(open('shop_dayhour_1125_1216_raw.json'))['data']
S = collections.defaultdict(lambda: [0, 0, 0, 0]); O = collections.defaultdict(lambda: [0, 0.0])
for r in sh['s']['tableData']['rows']:
    a = S[(r['day'], int(r['hour_of_day']))]
    for i, k in enumerate(('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')): a[i] += int(r[k])
for r in sh['o']['tableData']['rows']:
    a = O[(r['day'], int(r['hour_of_day']))]; a[0] += int(r['orders']); a[1] += float(r['gross_sales']) + float(r['discounts'])
M = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
for line in json.load(open('meta_hourly_1125_1216_raw.json'))['data']['data'].splitlines()[1:]:
    p = [x.strip().strip('"') for x in line.strip().split(',')]
    f = lambda x: 0.0 if x in ('null', '') else float(x)
    a = M[(p[0], int(p[1][:2]))]; a[0] += f(p[2]); a[1] += f(p[3]); a[2] += f(p[4])
def agg(d, hs):
    ses = sum(S[(d, h)][0] for h in hs); cart = sum(S[(d, h)][1] for h in hs); chk = sum(S[(d, h)][2] for h in hs); done = sum(S[(d, h)][3] for h in hs)
    n = sum(O[(d, h)][0] for h in hs); sales = sum(O[(d, h)][1] for h in hs)
    sp = sum(M[(d, h)][0] for h in hs); imp = sum(M[(d, h)][1] for h in hs); clk = sum(M[(d, h)][2] for h in hs)
    return dict(ses=ses, cart=cart, cr=cart / ses if ses else 0, chk=chk, done=done, comp=done / chk if chk else float('nan'), n=n, sales=sales,
                rate=n / ses if ses else 0, spend=sp, clk=clk, roas=sales / sp if sp else 0, cpm=sp / imp * 1000 if imp else 0, ctr=clk / imp if imp else 0,
                cpc=sp / clk if clk else 0, aov=sales / n if n else 0, vps=ses / sp * 1000 if sp else 0, ocl=n / clk if clk else 0)
days = sorted({d for d, h in S})
past = [d for d in days if '2026-11-25' <= d <= '2026-12-13']
out = []
out.append('■ 今日 12/16 の時間ごと（来訪・カート・決済画面・完了｜注文・売上｜広告費・クリック）')
for h in range(0, 19):
    s, o, m = S[('2026-12-16', h)], O[('2026-12-16', h)], M[('2026-12-16', h)]
    pv = [O[(d, h)][0] for d in past]
    out.append(f"  {h:>2}時台 来訪 {s[0]:>3}・カート {s[1]:>2}・決済 {s[2]:>2}・完了 {s[3]:>2}｜注文 {o[0]:>2}（過去19日の同じ時間 {min(pv)}〜{max(pv)}・真ん中 {st.median(pv):.0f}）・売上 {o[1]:>7,.0f}｜広告費 {m[0]:>6,.0f}・クリック {m[2]:>3.0f}")
def block(title, hs):
    t, y = agg('2026-12-16', hs), agg('2026-12-15', hs); P = [agg(d, hs) for d in past]
    out.append(f'\n■ {title} 今日 ↔ 昨日 12/15 ↔ 過去19日（11/25〜12/13）')
    for key, lab, fmt in (('n', '注文', '{:.0f}件'), ('ses', '来訪', '{:,.0f}'), ('spend', '広告費', '{:,.0f}円'), ('clk', 'リンククリック', '{:,.0f}'),
                          ('rate', '来訪あたりの注文', '{:.2%}'), ('ocl', 'クリックあたりの注文', '{:.2%}'), ('cr', 'カートに入れる割合', '{:.2%}'),
                          ('comp', '決済画面からの完了', '{:.0%}'), ('aov', '1注文の売上', '{:,.0f}円'), ('roas', '売上÷広告費', '{:.2f}'),
                          ('cpm', '1,000回見せる値段', '{:,.0f}円'), ('ctr', 'クリック率', '{:.2%}'), ('cpc', '1人呼ぶ値段', '{:.0f}円'), ('vps', '広告費1,000円あたりの来訪', '{:.1f}')):
        v = [r[key] for r in P if not (isinstance(r[key], float) and math.isnan(r[key]))]; low = sum(1 for x in v if x < t[key])
        out.append(f"- {lab}: 今日 {fmt.format(t[key])}｜昨日 {fmt.format(y[key])}｜過去 {fmt.format(min(v))}〜{fmt.format(max(v))}・真ん中 {fmt.format(st.median(v))}・今日より低い日 {low}/{len(v)}")
    pr = sum(r['n'] for r in P) / sum(r['ses'] for r in P); pc = sum(r['n'] for r in P) / sum(r['clk'] for r in P)
    pcart = sum(r['cart'] for r in P) / sum(r['ses'] for r in P)
    ps = sum(r['n'] for r in P) / sum(r['spend'] for r in P)
    def pcdf(k, lam): return sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k + 1))
    out.append(f"- 来訪×3% ＝ {t['ses']*0.03:.1f}件／過去の来訪あたり注文 {pr:.2%} なら {t['ses']*pr:.1f}件 ↔ 実際 {t['n']}件・この数以下 {pcdf(t['n'], t['ses']*pr):.1%}")
    out.append(f"- 過去のクリックあたり注文 {pc:.2%} なら {t['clk']*pc:.1f}件・この数以下 {pcdf(t['n'], t['clk']*pc):.1%}")
    out.append(f"- 過去の広告費あたり注文なら {t['spend']*ps:.1f}件・この数以下 {pcdf(t['n'], t['spend']*ps):.1%}")
    out.append(f"- カート: {t['cart']}/{t['ses']}・過去の割合 {pcart:.2%} なら {t['ses']*pcart:.1f}・この数以下 {pcdf(t['cart'], t['ses']*pcart):.1%}")
    return t
block('0〜12時台', range(0, 13))
t = block('13〜17時台', range(13, 18))
open('today_h17_1216.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
