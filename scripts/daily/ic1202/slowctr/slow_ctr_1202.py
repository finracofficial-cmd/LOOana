# -*- coding: utf-8 -*-
"""12/02 ユーザー「ゆっくり下がった形で動画追加するのも施策としてはアリ（ノーズは動画を変えたら売れた）」
配信中のキャンペーンごとに「出して最初の14日（広告費が出た日から）」と「直近14日 11/17〜11/30」（11/4 以降に出した商品は7日ずつ）のクリック率を比べる。
入力: ic1201/cpmsale/meta_camp_daily_0201_1130_raw.json（Meta・日×キャンペーン・広告費・表示・リンククリック）"""
import json, math, os, datetime
D = os.path.dirname(os.path.abspath(__file__)) + '/'
raw = json.load(open(D + '../../ic1201/cpmsale/meta_camp_daily_0201_1130_raw.json', encoding='utf-8'))['data']['data'].split('\n')[1:]
rows = {}
for r in raw:
    c = r.strip().split(',')
    if len(c) < 5: continue
    d, name, cost, imp, clk = c[0], c[1], float(c[2] or 0), int(c[3] or 0), int(c[4] or 0) if c[4] not in ('', 'null') else 0
    rows.setdefault(name, {})[d] = (cost, imp, clk)
ACTIVE = ['伸縮ガラスクリーナー', 'W固定スマホ車載ホルダー', 'ナノガラス脱毛パッド', 'ワイド水切りワイパー', '4-in-1マルチクリーナー', 'スマートノーズEMS美顔器v2', '快適マジックインソール v3', '360°マルチクリップ車載スマホホルダー', 'クリアビューレインガードフィルムv2', '2WAY防眩サンバイザー', 'カタログ全部（テスト）']
L = []; P = L.append
P('■ クリック率: 出して最初の14日（広告費が出た最初の日から14日）↔ 直近14日（11/17〜11/30）。差の幅は ±2σ（クリック数から）')
last = [(datetime.date(2026, 11, 17) + datetime.timedelta(i)).isoformat() for i in range(14)]
def agg(r, ds): return [sum(r.get(d, (0, 0, 0))[i] for d in ds) for i in (0, 1, 2)]
def cmp(a, b):
    ca, cb = a[2] / a[1], b[2] / b[1]; ratio = cb / ca; se = math.sqrt(1 / a[2] + 1 / b[2])
    return ca, cb, ratio, ratio * math.exp(-2 * se), ratio * math.exp(2 * se)
def span(d0, n): return [(datetime.date.fromisoformat(d0) + datetime.timedelta(i)).isoformat() for i in range(n)]
for n in ACTIVE:
    r = rows.get(n)
    if not r: P(f'  {n}: データなし'); continue
    days = sorted(d for d, v in r.items() if v[0] > 0); start = days[0]
    W = 14 if start <= '2026-11-03' else 7
    lw = span((datetime.date(2026, 11, 30) - datetime.timedelta(W - 1)).isoformat(), W)
    fw = span(start, W)
    if fw[-1] >= lw[0]: P(f'  {n}: 出してからの日数が足りない（{start}〜）'); continue
    a, b = agg(r, fw), agg(r, lw); ca, cb, ratio, lo, hi = cmp(a, b)
    s = f'  {n}（{W}日ずつ）: 最初 {fw[0][5:]}〜{fw[-1][5:]} {ca*100:.2f}%・クリック1回 {a[0]/a[2]:.0f}円 → 直近 {lw[0][5:]}〜{lw[-1][5:]} {cb*100:.2f}%・{b[0]/b[2]:.0f}円｜比 {ratio:.2f}（幅 {lo:.2f}〜{hi:.2f}）'
    # いちばん良かった14日（連続する暦日・各日に広告費あり・クリック500以上・直近の窓より前）
    best = None
    for d0 in days:
        w = span(d0, W)
        if w[-1] >= lw[0] or not all(r.get(d, (0,))[0] > 0 for d in w): continue
        x = agg(r, w)
        if x[2] >= 500 and (best is None or x[2] / x[1] > best[1][2] / best[1][1]): best = (w, x)
    if best:
        _, cb2, ratio2, lo2, hi2 = cmp(best[1], b)
        s += f'｜いちばん良かった{W}日 {best[0][0][5:]}〜{best[0][-1][5:]} {best[1][2]/best[1][1]*100:.2f}% → 比 {ratio2:.2f}（幅 {lo2:.2f}〜{hi2:.2f}）'
    flag = [k for k, h in (('最初', hi), ('いちばん良かった時', hi2 if best else 9)) if h < 0.75]
    P(s + ('｜★ ' + '・'.join(flag) + 'より25%以上低い（ぶれの外）' if flag else ''))
open(D + 'slow_ctr_1202.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))
