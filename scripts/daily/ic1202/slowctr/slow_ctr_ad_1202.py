# -*- coding: utf-8 -*-
"""12/02 基準3（長い落ち込み）を「広告1本ずつ」で数え直す。基準の文は「その広告自身の過去と比べる」なので、キャンペーンで合わせた
slow_ctr_1202.py は、広告の入れ替わり・取り分の変化が混ざる（ガラスクリーナーは sabu の動画が元からクリック率が低い）。
入力: ../glass/ad_daily_0907_1201_raw.json・wkotei_ad_daily_0801_1201_raw.json・nano_ad_daily_0510_1201_raw.json（Meta・日×広告）"""
import json, math, os, datetime
D = os.path.dirname(os.path.abspath(__file__)) + '/'
def load(f, idcol):
    out = {}
    for r in json.load(open(D + f, encoding='utf-8'))['data']['data'].split('\n')[1:]:
        c = r.strip().replace('"', '').split(',')
        k = c[idcol]; off = idcol + 1
        out.setdefault(k, {})[c[0]] = (float(c[off]), int(c[off + 1]), int(c[off + 2] or 0) if c[off + 2] not in ('null',) else 0, int(c[off + 3]) if c[off + 3] not in ('', 'null') else 0)
    return out
G = load('../glass/ad_daily_0907_1201_raw.json', 1); W = load('wkotei_ad_daily_0801_1201_raw.json', 3); N = load('nano_ad_daily_0510_1201_raw.json', 3)
ADS = [('ガラスクリーナー 主 の広告A', G['52565416390412']), ('ガラスクリーナー sabu の広告A', G['52574893796212']),
       ('W固定 主 の広告A', W['52550574687012']), ('W固定 -sab の広告B', W['52576417698612']), ('ナノ２ の広告A（動画 0510）', N['6982375685008'])]
span = lambda d0, n: [(datetime.date.fromisoformat(d0) + datetime.timedelta(i)).isoformat() for i in range(n)]
agg = lambda r, ds: [sum(r.get(d, (0, 0, 0, 0))[i] for d in ds) for i in range(4)]
LAST = span('2026-11-18', 14)
L = []; P = L.append
P('■ 基準3を広告1本ずつで: いちばん良かった14日（クリック500以上・毎日配信あり・直近の窓より前）↔ 直近14日（11/18〜12/01）')
for nm, r in ADS:
    b = agg(r, LAST); best = None
    for d0 in sorted(r):
        w = span(d0, 14)
        if w[-1] >= LAST[0] or not all(r.get(d, (0,))[0] > 0 for d in w): continue
        x = agg(r, w)
        if x[2] >= 500 and (best is None or x[2] / x[1] > best[1][2] / best[1][1]): best = (w, x)
    x = best[1]; ratio = (b[2] / b[1]) / (x[2] / x[1]); se = math.sqrt(1 / x[2] + 1 / b[2]); lo, hi = ratio * math.exp(-2 * se), ratio * math.exp(2 * se)
    P(f'  {nm}: いちばん良かった {best[0][0][5:]}〜{best[0][-1][5:]} {x[2]/x[1]*100:.2f}%・クリック1回 {x[0]/x[2]:.0f}円 → 直近 {b[2]/b[1]*100:.2f}%・{b[0]/b[2]:.0f}円（広告費 1日 {b[0]/14:,.0f}）｜比 {ratio:.2f}（幅 {lo:.2f}〜{hi:.2f}）' + ('｜★ 当たる' if hi < 0.75 else ('｜線の上（25%低いが幅が 0.75 にかかる）' if ratio < 0.75 else '｜当たらない')))
open(D + 'slow_ctr_ad_1202.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
