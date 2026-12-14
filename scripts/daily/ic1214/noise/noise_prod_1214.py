# -*- coding: utf-8 -*-
"""12/14 16時台 ユーザー「商品によってはブレが多いね。どうしようね」。
入力: ../../o1213/prod_profit_1213.txt（12/07〜12/13 の商品ごとの個数・倍率）。
個数を注文の代わりに使う（まとめ買いがあるので、ぶれは実際より少し小さく出る＝目安）。
本当の倍率が 1.5 の商品が、偶然だけで「1日 1.25 未満」「2日続けて 1.25 未満」「7日で 1.25 未満」になる確率（ポアソン）。"""
import re, math
def pcdf(k, lam):
    return sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(0, int(k) + 1))
out = ['商品 | 1日の個数（7日平均） | 1日の倍率のぶれ（±1σ） | 本当は1.5でも 1日<1.25 | 2日続けて<1.25 | 7日<1.25']
for line in open('../../o1213/prod_profit_1213.txt', encoding='utf-8'):
    if line.startswith('TOTAL') or '|' not in line: continue
    name = line.split('|')[0].strip()
    m = re.search(r'7日 [^（]*（[^）]*・(\d+)個・倍率([\d.]+)', line)
    if not m: continue
    n7 = int(m.group(1)); lam = n7 / 7
    if lam < 2 or name.startswith('カタログ'): continue
    thr = 1.25 / 1.5
    p1 = pcdf(math.ceil(lam * thr) - 1, lam)
    p7 = pcdf(math.ceil(lam * 7 * thr) - 1, lam * 7)
    out.append(f"{name} | {lam:.1f}個 | ±{100/math.sqrt(lam):.0f}% | {p1:.0%} | {p1*p1:.0%} | {p7:.0%}")
seen = set(); res = []
for l in out:
    if l not in seen: seen.add(l); res.append(l)
open('noise_prod_1214.txt', 'w', encoding='utf-8').write('\n'.join(res) + '\n'); print('\n'.join(res))
