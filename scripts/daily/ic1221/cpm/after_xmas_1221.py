# 12/21 ユーザー「クリスマス超えると安くなるの？もっと幅広にしらべて」「スピンは今の状況をみても追加したほうがいいか？」
import json, re
L = json.load(open('acct_daily_20251210_20260131_raw.json'))['data']['data'].splitlines()[1:]
D = {}
for l in L:
    d, c, i, k = l.strip().split(',')
    D[d] = (float(c), float(i), float(k) if k != 'null' else 0)
out = ['■ LOOTY の去年の年末年始（アカウントを始めたばかり・1日 3千〜1.6万円・商品も今と違う＝今年とは比べられない）']
for a, b, name in [('2025-12-17', '2025-12-25', '12/17〜12/25'), ('2025-12-26', '2025-12-28', '12/26〜12/28（配信なし）'), ('2025-12-29', '2026-01-03', '12/29〜1/3'), ('2026-01-04', '2026-01-10', '1/4〜1/10'), ('2026-01-11', '2026-01-17', '1/11〜1/17'), ('2026-01-18', '2026-01-24', '1/18〜1/24'), ('2026-01-25', '2026-01-31', '1/25〜1/31')]:
    c = sum(v[0] for d, v in D.items() if a <= d <= b); i = sum(v[1] for d, v in D.items() if a <= d <= b); k = sum(v[2] for d, v in D.items() if a <= d <= b)
    out.append(f"  {name}: 広告費 {c:,.0f}・1,000回 {c/i*1000:,.0f}円・1人 {c/k:.0f}円" if i else f"  {name}: 広告費 0")
S = json.load(open('spin_1219_1221_raw.json'))['data']['data'].splitlines()[1:]
out += ['', '■ 電動スピンスクラバー（広告A・12/21 は 10時台の途中）']
tc = ti = tk = tv = 0
for l in S:
    p = l.strip().split(','); d = p[0]; c, i, k, v = float(p[2]), float(p[3]), float(p[4]), float(p[5])
    tc += c; ti += i; tk += k; tv += v
    out.append(f"  {d}: 広告費 {c:,.0f}・表示 {i:.0f}・クリック {k:.0f}・1人 {c/k:.0f}円・1,000回 {c/i*1000:,.0f}円・3秒まで見た {v/i:.1%}・見た人が押す {k/v:.1%}")
gross = 2 * (15960 - 1596) - 4 * 2605
out.append(f"  3日: 広告費 {tc:,.0f}・クリック {tk:.0f}・1人 {tc/tk:.0f}円・見た人が押す {tk/tv:.1%}・来訪 57・注文 2（2個ずつ・1件 14,364円）・粗利 {gross:,}・倍率 {gross/tc:.2f}・来た1人から残る粗利 {gross/57:.0f}円 → 1.25 に 1人 {gross/57/1.25:.0f}円以下・1.5 に {gross/57/1.5:.0f}円以下")
out.append(f"  1個ずつの注文だったら: 粗利 {2*(7980-2605):,} → 倍率 {2*(7980-2605)/tc:.2f}（注文2件では言い切れない）")
open('after_xmas_1221.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
