# -*- coding: utf-8 -*-
"""12/22 昼 cutline_1222 の確かめ: 広告の印つきの注文だけで数えても、下げる線に当たった商品のその後の7日は黒字か（低めに出る側の数え方）。
商品×日は cutline_1222.py と同じ選び方（11/08〜12/15 の朝。印の記録は 10/30〜）。印つきの売上（値引後）× その商品の粗利率（同じ7日）÷ 広告費。
あわせて ①12/16〜12/22 に下げた分のうち、7日が 1.25 以上だったもの ②いまの日予算で「1.25 以上は下げない」にしたら、の大きさ を出す。"""
import csv, re, collections, datetime, contextlib, io
R = '/home/user/LOOana/'
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('cutline_1222.py', encoding='utf-8').read())
base_rec = rec
src2 = open(R + 'scripts/start_here.py', encoding='utf-8').read(); i = src2.index("ALIAS = {"); j = src2.index('# 印つきの注文', i)
ns = {}; exec(src2[i:j], ns); ALIAS = ns['ALIAS']
strip = lambda c: re.sub(r'\s*[vV]\d+(-\d+)?$', '', c).strip()
id2c = {}
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')): id2c[r['ad_id']] = strip(r['campaign'])
UR = list(csv.DictReader(open(R + 'data/daily/daily_utm_content.csv', encoding='utf-8')))
assert all(float(r['disc']) >= 0 for r in UR)          # 値引きは正の数で入っている → 値引後 ＝ gross − disc
camp = {}
for r in UR:
    c = id2c.get(r['utm_content']) or (strip(ALIAS[r['utm_content']][0]) if r['utm_content'] in ALIAS else None)
    if c and r['utm_campaign']: camp.setdefault(r['utm_campaign'], collections.Counter())[c] += 1
camp = {k: v.most_common(1)[0][0] for k, v in camp.items()}
T = collections.defaultdict(lambda: collections.defaultdict(float)); miss = collections.Counter(); tot = 0
for r in UR:
    net = float(r['gross']) - float(r['disc'])
    if not r['utm_campaign']: continue
    tot += net; c = camp.get(r['utm_campaign'])
    if c is None: miss[r['utm_campaign']] += net; continue
    T[c][r['date']] += net
out = []; O = out.append
O(f"印つきの売上のうち商品に結べた割合 {1 - sum(miss.values())/tot:.1%}（結べない残りは カタログ全部（テスト）など）")
def cname(n):
    k = [c for c in T if c == n or c.startswith(n) or n.startswith(c)]
    return k
use = [r for r in base_rec if r['t'] >= '2026-11-08' and cname(r['n'])]
def show2(lab, f):
    x = [r for r in use if f(r)]
    if not x: O(f'  {lab}: なし'); return
    ad = tg = gp = 0
    for r in x:
        p = PP[r['n']]; fa = [D(r['t'], k) for k in range(7)]; fa = [d for d in fa if d in p and p[d]['ad'] >= 1000]
        s = sum(p[d]['sales'] for d in fa); g_ = sum(p[d]['sales'] - (p[d]['cost'] or 0) for d in fa); m = g_ / s if s else 0.73
        t_ = sum(T[c][d] for c in cname(r['n']) for d in fa); ad += r['af']; tg += t_ * m; gp += r['gf']
    net = (tg - ad - tg / 0.732 * FEE) / ad
    O(f"  {lab}: {len(x)}日・{len(set(r['n'] for r in x))}商品｜その後の7日の倍率 全部の注文 {gp/ad:.2f}・印つきの注文だけ {tg/ad:.2f}｜印つきだけで数えた 広告費1万円あたりの利益（手数料のあと）{net*1e4:+,.0f}円")
show2('下げる線（前日 1.25 未満・7日 1.5 未満）', lambda r: r['m1'] < 1.25 and r['m7'] < 1.5)
show2('　うち 7日 1.25〜1.5', lambda r: r['m1'] < 1.25 and 1.25 <= r['m7'] < 1.5)
show2('　うち 7日 1.05〜1.25', lambda r: r['m1'] < 1.25 and 1.05 <= r['m7'] < 1.25)
show2('上げる線（前日・7日とも 1.5 以上）', lambda r: r['m1'] >= 1.5 and r['m7'] >= 1.5)
show2('全部', lambda r: True)
open('cutline_tag_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out)); print(miss.most_common(8))
