# -*- coding: utf-8 -*-
"""まとめ買いの枠に「セール前の価格」を出した（Pumper Offer 1 の compareToPrice false→true・2026-12-18 23:35）前後の見張り。
2026-12-18 ユーザー「商品を選ぶときにセール前の価格を基にそこからさらに割引という見せ方にしたので、そこでのCVR変化も確認するようにウォッチして」

使い方: python3 compare_watch.py <後の始まり> <後の終わり>   （日付は YYYY-MM-DD・後の期間がまだ無ければ前だけ出す）
入力: このフォルダの *_raw.json（ShopifyQL の結果。別名が fa/ha=店全体の来訪・fp/hp=広告から来た来訪・so/hs=注文・vip/hv=VIP特典の行）。
      後の期間を見るときは、同じ4本を同じ別名の形で取り直して、このフォルダに保存してから回す（12/22・12/26 の朝）。
"""
import json, glob, math, sys, datetime, collections, os

HERE = os.path.dirname(os.path.abspath(__file__))
D = collections.defaultdict(dict)
KIND = {'fa': 'all', 'ha': 'all', 'fp': 'paid', 'hp': 'paid', 'so': 'sales', 'hs': 'sales', 'vip': 'vip', 'hv': 'vip'}
for f in sorted(glob.glob(os.path.join(HERE, '*_raw.json'))):
    x = json.load(open(f, encoding='utf-8')); x = x.get('data', x)
    for alias, v in x.items():
        k = KIND.get(alias.rstrip('0123456789'))
        if not k: continue
        for r in v['tableData']['rows']:
            D[r['day']][k] = r

def dt(s): return datetime.date.fromisoformat(s)
def days(a, b):
    d = dt(a)
    while d <= dt(b):
        yield d.isoformat(); d += datetime.timedelta(1)

def agg(a, b):
    s = collections.Counter(); n = 0
    for d in days(a, b):
        r = D.get(d)
        if not r or not all(k in r for k in ('all', 'paid', 'sales', 'vip')): continue
        n += 1
        s['ses'] += int(r['all']['sessions']); s['cart'] += int(r['all']['sessions_with_cart_additions'])
        s['chk'] += int(r['all']['sessions_that_reached_checkout']); s['done'] += int(r['all']['sessions_that_completed_checkout'])
        s['pses'] += int(r['paid']['sessions']); s['pcart'] += int(r['paid']['sessions_with_cart_additions'])
        s['pdone'] += int(r['paid']['sessions_that_completed_checkout'])
        s['ord'] += int(r['sales']['orders']); s['units'] += int(r['sales']['net_items_sold'])
        s['net'] += float(r['sales']['gross_sales']) + float(r['sales']['discounts'])
        s['vip'] += int(r['vip']['orders'])
    s['days'] = n
    return s

# 割合の物差し（分子, 分母, 名前）
M = [('cart', 'ses', 'カートに入れる割合（店全体）'),
     ('pcart', 'pses', 'カートに入れる割合（広告から来た人）'),
     ('chk', 'cart', '決済画面へ進む割合（カートに入れた人のうち）'),
     ('done', 'chk', '決済画面からの完了'),
     ('ord', 'ses', '来訪あたりの注文'),
     ('pdone', 'pses', '広告から来た人の買う割合'),
     ('vip', 'ord', '2個以上か7,000円以上の注文の割合（VIP特典の行）')]

def val(s, a, b): return s[a] / s[b] if s[b] else float('nan')
def upo(s): return (s['units'] - s['vip']) / s['ord'] if s['ord'] else float('nan')   # VIP特典の行は個数から除く
def aov(s): return s['net'] / s['ord'] if s['ord'] else float('nan')

out = []
def p(*x): out.append(' '.join(str(i) for i in x))

# ① 何も変えていない週どうしで、どれだけ動くか（12/18 で終わる7日ずつ・10/10 から）
end = dt('2026-12-18'); W = []
while True:
    a = end - datetime.timedelta(6)
    if a < dt('2026-10-05'): break
    W.append((a.isoformat(), end.isoformat())); end = a - datetime.timedelta(1)
W = W[::-1]
p('■ ① 7日ずつ（10/10〜12/18・11週）の前の週比のぶれ。店の作りを変えた週も入っている（11/19 の追従バー・12/15 の安心の4項目 など）')
band = {}
names = [m[2] for m in M] + ['1注文の個数（VIP特典の行を除く）', '1注文の売上（値引後）']
series = {nm: [] for nm in names}
for a, b in W:
    s = agg(a, b)
    for (n_, d_, nm) in M: series[nm].append(val(s, n_, d_))
    series[names[-2]].append(upo(s)); series[names[-1]].append(aov(s))
for nm in names:
    r = sorted(series[nm][i] / series[nm][i - 1] for i in range(1, len(series[nm])))
    band[nm] = (r[0], r[-1], r[len(r) // 2])
    p(f'  {nm}: 前の週比 ×{r[0]:.2f}〜×{r[-1]:.2f}（真ん中 ×{r[len(r)//2]:.2f}・{len(r)}回）')

# ② 比べる前の期間
B = [('12/12〜12/18（7日・12/15 夕方の安心の4項目を挟む）', '2026-12-12', '2026-12-18'),
     ('12/16〜12/18（3日・安心の4項目のあと・今回の変更の直前）', '2026-12-16', '2026-12-18'),
     ('12/04〜12/17（14日）', '2026-12-04', '2026-12-17')]
p('')
p('■ ② 前の数字（変更は 12/18 23:35・12/18 は変更前として数える）')
for lab, a, b in B:
    s = agg(a, b)
    p(f'  {lab}: 来訪 {s["ses"]:,}・注文 {s["ord"]}・' + '・'.join(f'{nm} {val(s, n_, d_):.2%}' for n_, d_, nm in M)
      + f'・1注文の個数 {upo(s):.3f}・1注文の売上 {aov(s):,.0f}円・来訪あたりの売上 {s["net"]/s["ses"]:,.1f}円')

# ③ 後の期間があれば比べる
if len(sys.argv) >= 3:
    a2, b2 = sys.argv[1], sys.argv[2]
    s2 = agg(a2, b2)
    p('')
    p(f'■ ③ 後 {a2}〜{b2}（{s2["days"]}日）: 来訪 {s2["ses"]:,}・注文 {s2["ord"]}')
    if s2['days'] == 0:
        p('  後の期間のデータがまだ無い')
    for lab, a, b in B[:2]:
        s1 = agg(a, b)
        p(f'  ↔ {lab}')
        for n_, d_, nm in M:
            r1, r2 = val(s1, n_, d_), val(s2, n_, d_)
            se = math.sqrt(r1 * (1 - r1) / s1[d_] + r2 * (1 - r2) / s2[d_]) if s2[d_] else float('nan')
            z = (r2 - r1) / se if se else float('nan')
            lo, hi, _ = band[nm]
            note = '週どうしのぶれの外（上）' if r2 / r1 > hi else ('週どうしのぶれの外（下）' if r2 / r1 < lo else '週どうしのぶれの中')
            p(f'    {nm}: {r1:.2%} → {r2:.2%}（×{r2/r1:.2f}・数の少なさだけなら {z:+.1f}σ・{note}）')
        p(f'    1注文の個数: {upo(s1):.3f} → {upo(s2):.3f}（×{upo(s2)/upo(s1):.2f}）・1注文の売上: {aov(s1):,.0f} → {aov(s2):,.0f}円（×{aov(s2)/aov(s1):.2f}）')

txt = '\n'.join(out) + '\n'
tag = (sys.argv[2].replace('-', '')[4:] if len(sys.argv) >= 3 else 'base')
open(os.path.join(HERE, f'compare_watch_{tag}.txt'), 'w', encoding='utf-8').write(txt); print(txt)
