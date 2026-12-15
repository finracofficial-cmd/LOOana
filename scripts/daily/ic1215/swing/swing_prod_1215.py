# -*- coding: utf-8 -*-
"""12/15 15時台 ユーザー「なんで1日で売れたり売れなかったりぶれたりする商品もあれば安定してる商品もあるの？」
11/16〜12/13 の28日（12/14 は Meta の障害の日なので外す）。商品ごとに、1日の注文・倍率・利益のぶれを、
①注文の少なさ（偶然だけで出る分）②まとめ買い ③儲けの薄さ（倍率が1に近いと利益が大きく揺れる）④広告費の日ごとの変化 に分ける。
数字はすべて data/daily と Shopify の商品×日の注文（shop_prod_day_1116_1213_raw.json）から読む。"""
import csv, sys, json, math, re, collections, datetime, statistics as st
R = '/home/user/LOOana/'
src = open(R + 'scripts/product_tabs.py').read()
g = dict(csv=csv, sys=sys, collections=collections, datetime=datetime, SALES=R + 'data/daily/daily_sales.csv', AD=R + 'data/daily/daily_ad.csv', SNAP=R + 'data/budget-snapshots.csv', INTO=None)
exec(src[src.index('COST = {'):src.index('# ---- スタイル ----')], g); exec(src[src.index('def _mixed_qty'):src.index('def block(')], g)
D0, D1 = datetime.date(2026, 11, 16), datetime.date(2026, 12, 13)
days = [(D0 + datetime.timedelta(k)).isoformat() for k in range((D1 - D0).days + 1)]
NAMES = list(g['S'])
def short(t):
    if not t: return None
    t = re.sub(r'【[^】]*】', '', t).replace('LOOTY', '').strip()
    hit = [n for n in NAMES if n and n in t]
    return max(hit, key=len) if hit else None
OD = collections.defaultdict(lambda: collections.defaultdict(int)); IT = collections.defaultdict(int); ON = collections.defaultdict(int)
for r in json.load(open('shop_prod_day_1116_1213_raw.json'))['data']['d']['tableData']['rows']:
    n = short(r['product_title'])
    if not n: continue
    d = r['day'][:10]; OD[n][d] += int(r['orders']); ON[n] += int(r['orders']); IT[n] += int(r['net_items_sold'])
rows = []
for n in NAMES:
    s = {r['date']: r for r in g['series'](n)}
    cost = [(s[d]['ad'] or 0) if d in s else 0 for d in days]          # 広告費（'cost' は原価）
    prof = [(s[d]['profit'] or 0) if d in s else 0 for d in days]
    if sum(1 for c in cost if c > 0) < 21 or ON[n] < 28 * 2: continue   # 28日のうち21日以上広告を出し、1日2件以上売れた商品だけ
    od = [OD[n][d] for d in days]
    lam = st.mean(od)
    gp = [p + c for p, c in zip(prof, cost)]                 # 粗利（売上−値引−原価）
    r_ = sum(gp) / sum(cost)
    ratio = [a / c for a, c in zip(gp, cost) if c > 0]
    rows.append(dict(n=n, lam=lam, od_sd=st.pstdev(od), disp=st.pstdev(od) / math.sqrt(lam), k=IT[n] / ON[n], r=r_,
                     lev=r_ / (r_ - 1) if r_ > 1 else float('inf'), cost_cv=st.pstdev(cost) / st.mean(cost),
                     ratio_cv=st.pstdev(ratio) / st.mean(ratio), only=1 / math.sqrt(lam),
                     pm=st.mean(prof), psd=st.pstdev(prof), zero=sum(1 for x in od if x == 0), red=sum(1 for x in prof if x < 0)))
rows.sort(key=lambda x: -x['lam'])
out = [f'■ 商品ごとの日ぶれ（{days[0]}〜{days[-1]}・{len(days)}日・広告を21日以上出し1日2件以上売れた商品）',
       '  列: 1日の注文（平均・ぶれ・偶然だけの何倍）｜1注文の個数｜倍率と「利益は倍率の何倍揺れるか」｜広告費の日ごとのぶれ｜1日の倍率のぶれ（実際・注文の数だけなら）｜1日の利益（平均・ぶれ）｜注文0の日・赤字の日']
for x in rows:
    out.append(f"  {x['n'][:20]:20s} 注文 {x['lam']:4.1f}件/日 ±{x['od_sd']:3.1f}（偶然の {x['disp']:.2f}倍）｜{x['k']:.2f}個｜倍率 {x['r']:.2f}・利益は {x['lev']:.1f}倍揺れる｜広告費 ±{x['cost_cv']:.0%}｜"
               f"倍率のぶれ ±{x['ratio_cv']:.0%}（数だけなら ±{x['only']:.0%}）｜利益 {x['pm']:+8,.0f}/日 ±{x['psd']:6,.0f}（±{x['psd']/abs(x['pm']) if x['pm'] else float('nan'):.0%}）｜0件 {x['zero']}日・赤字 {x['red']}日")
# 店全体（くらべる用）
ORD = {r['date']: int(r['orders']) for r in csv.DictReader(open(R + 'data/daily/daily_order_bands.csv'))}
lam = st.mean(ORD[d] for d in days)
out.append(f"  （店全体）            注文 {lam:4.1f}件/日 ±{st.pstdev([ORD[d] for d in days]):3.1f}（偶然の {st.pstdev([ORD[d] for d in days])/math.sqrt(lam):.2f}倍）・数だけなら倍率のぶれ ±{1/math.sqrt(lam):.0%}")
# 相関: 倍率のぶれは何で決まるか
xs = [x['only'] for x in rows]; ys = [x['ratio_cv'] for x in rows]
mx, my = st.mean(xs), st.mean(ys)
cor = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys))
out.append(f"■ 1日の倍率のぶれと「注文の数だけで出るぶれ（1/√注文）」の相関 {cor:+.2f}（{len(rows)}商品）・実際 ÷ 数だけ の真ん中 {st.median([y / x for x, y in zip(xs, ys)]):.2f}倍")
open('swing_prod_1215.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
# 注文の「偶然を超えるぶれ」のうち、広告費の日ごとの増減で説明がつく分（見込み＝その日の広告費に比例）
out.append('■ 広告費の量をそろえた注文のぶれ（見込み＝28日の注文 × その日の広告費の割合）')
for n in [x['n'] for x in rows]:
    s = {r['date']: r for r in g['series'](n)}
    cost = [(s[d]['ad'] or 0) if d in s else 0 for d in days]; od = [OD[n][d] for d in days]
    e = [sum(od) * c / sum(cost) for c in cost]
    chi = [(o - x) ** 2 / x for o, x in zip(od, e) if x > 0.5]
    out.append(f"  {n[:20]:20s} 偶然の {math.sqrt(st.mean(chi)):.2f}倍（広告費をそろえる前 {next(x['disp'] for x in rows if x['n']==n):.2f}倍）")
open('swing_prod_1215.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out[-10:]))
