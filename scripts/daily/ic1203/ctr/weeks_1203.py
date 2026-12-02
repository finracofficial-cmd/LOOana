# -*- coding: utf-8 -*-
"""ワイド水切りワイパー・快適マジックインソール（v3 からの分）・伸縮ガラスクリーナーの週ごとの 倍率・利益/日・広告費/日（an1203.py の関数）"""
import io, contextlib, datetime
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/an1203.py').read(), g)
W, A, ALLD = g['W'], g['A'], g['ALLD']
def weeks(start):
    s = datetime.date.fromisoformat(start); out = []
    while s.isoformat() <= ALLD[-1]:
        ds = [d for d in ALLD if s.isoformat() <= d < (s + datetime.timedelta(7)).isoformat()]
        if ds: out.append(ds)
        s += datetime.timedelta(7)
    return out
for n, start in [('ワイド水切りワイパー', '2026-11-04'), ('快適マジックインソール', '2026-11-16'), ('伸縮ガラスクリーナー', '2026-10-21')]:
    print('■', n)
    for ds in weeks(start):
        N, Q, K = W(ds); a = A(ds, n); s = N.get(n, 0); k = K.get(n, 0)
        if a: print(f"  {ds[0][5:]}〜{ds[-1][5:]}（{len(ds)}日）: 倍率 {(s-k)/a:.2f}・利益 {(s-k-a)/len(ds):+,.0f}/日・広告費 {a/len(ds):,.0f}/日・{Q.get(n,0)}個")
