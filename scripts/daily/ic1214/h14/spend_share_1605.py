# -*- coding: utf-8 -*-
"""12/14 16:0x ユーザー「今日の消費は六万九千円だった」（広告マネージャの画面の数字・こちらでは取得できず）。
過去21日で、1日の広告費のうち 0〜15時台に使った割合を並べる。入力: ../h09/meta_hourly_1123_1214_raw.json"""
import json, collections, statistics as st
raw = json.load(open('../h09/meta_hourly_1123_1214_raw.json'))['data']['data'].splitlines()[1:]
D = collections.defaultdict(lambda: [0.0, 0.0])
for line in raw:
    d, rest = line.strip().split(',', 1)
    hh, rest = rest.split('",', 1)
    h = int(hh.strip('"')[:2]); c = float(rest.split(',')[0] or 0)
    D[d][1] += c
    if h <= 15: D[d][0] += c
sh = [a / b for d, (a, b) in sorted(D.items()) if d < '2026-12-14' and b > 0][-21:]
print(f"0〜15時台に1日の広告費の何割を使ったか（過去21日）: {min(sh):.1%}〜{max(sh):.1%}・真ん中 {st.median(sh):.1%}")
