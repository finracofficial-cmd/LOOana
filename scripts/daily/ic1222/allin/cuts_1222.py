# -*- coding: utf-8 -*-
"""12/22 昼 毎日版を始める前（12/16 朝の記録・合計 150,900）と いま（12/22 の変更のあと・143,500）の日予算を商品ごとに比べ、
「7日（12/15〜21）の倍率が 1.25 以上なのに減っている分」を合計する。利益の目安は cutline_1222・cutline_tag_1222 の「下げる線・7日 1.25〜1.5」のその後の7日の実績。"""
import csv, re, collections, contextlib, io
R = '/home/user/LOOana/'
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('cutline_1222.py', encoding='utf-8').read())
S = collections.OrderedDict()
for r in csv.DictReader(open(R + 'data/budget-snapshots.csv', encoding='utf-8')): S.setdefault(r['snapshot_date'], []).append((r['campaign'], r['adset'], float(r['daily_budget'] or 0)))
strip = lambda c: re.sub(r'\s*[vV]\d+(-\d+)?$', '', c).strip()
def state(full, parts=()):
    s = {(c, a): b for c, a, b in S[full]}
    for k in parts:
        for c, a, b in S[k]: s[(c, a)] = b
    t = collections.Counter()
    for (c, a), b in s.items(): t[strip(c)] += b
    return t
A = state('2026-12-16'); B = state('2026-12-22', ['2026-12-22a'])
assert sum(A.values()) == 150900 and sum(B.values()) == 143500
wk = [D('2026-12-21', -k) for k in range(7)]
out = []; O = out.append; hi = lo = stop = new = up = 0
O('■ 商品ごとの日予算: 12/16 朝（毎日版の前） → いま｜7日（12/15〜21）の倍率')
for c in sorted(set(A) | set(B), key=lambda c: (B.get(c, 0) - A.get(c, 0))):
    a, b = A.get(c, 0), B.get(c, 0)
    if a == b == 0: continue
    prod = c if c in PP else next((n for n in PP if c.startswith(n) or n.startswith(c)), None)
    m = None
    if prod:
        ad, gp = win(PP[prod], wk); m = gp / ad if ad else None
    if c.startswith('カタログ'): m = 1.94          # カタログは印つきの注文の7日（an1222）
    lab = ''
    if b < a:
        if b == 0: stop += a - b; lab = '停止'
        elif m is not None and m >= 1.25: hi += a - b; lab = '7日 1.25 以上なのに減'
        else: lo += a - b; lab = '7日 1.25 未満で減'
    elif b > a:
        if a == 0: new += b; lab = '新しい商品'
        else: up += b - a; lab = '増'
    O(f"  {c}: {a:,.0f} → {b:,.0f}（{b-a:+,.0f}）｜{'—' if m is None else f'{m:.2f}'}｜{lab}")
O(f"■ 減った分: 7日が 1.25 以上の商品 −{hi:,.0f}円・1.25 未満の商品 −{lo:,.0f}円・停止 −{stop:,.0f}円｜増えた分: 新しい商品 +{new:,.0f}円・増額 +{up:,.0f}円｜合計 {sum(A.values()):,.0f} → {sum(B.values()):,.0f}円")
O(f"  7日が 1.25 以上なのに減らした {hi:,.0f}円の利益の目安（その後の7日の実績 広告費1万円あたり +2,814〜+4,218円）: 1日 {hi*0.2814:,.0f}〜{hi*0.4218:,.0f}円")
cpo = 159305 * 7 / 381                        # 7日（12/15〜21）の広告費 ÷ 注文（levers_1222）
O(f"  その {hi:,.0f}円で来ていた注文の目安: 広告費 {cpo:,.0f}円で1件 → 1日 {hi/cpo:.1f}件（印つきの注文だけの割合 1.30/1.47 なら {hi/cpo*1.30/1.47:.1f}件）")
T = [(k, sum(x[2] for x in v)) for k, v in S.items() if len(v) > 20 and k >= '2026-11-20']
O('■ 日予算の合計（朝の全部の記録）: ' + ' → '.join(f'{k[5:]} {b:,.0f}' for k, b in T))
open('cuts_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
