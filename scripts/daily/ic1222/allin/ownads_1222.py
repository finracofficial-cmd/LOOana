# -*- coding: utf-8 -*-
"""12/22 昼 伸縮ガラスクリーナー: LOOTY の車の広告どうしで、同じ人（45歳以上の男性など）を取り合っていないか。
保存済みの年代×性別（11/2〜11/22 と 12/8〜12/21）だけ。1日あたりの表示・広告費を、車まわりのほかの広告と並べる。"""
import json, re, collections
D = '/home/user/LOOana/scripts/daily/ic1222/glass/'
def rows(f):
    t = json.load(open(D + f)); L = t['data']['data'].splitlines(); h = re.search(r'\{(.*)\}', L[0]).group(1).split(','); n = len(h); r = []
    for l in L[1:]:
        p = l.strip().split(',')
        if len(p) > n: p = [','.join(p[:len(p) - n + 1])] + p[len(p) - n + 1:]
        r.append(dict(zip(h, p)))
    return r
F = lambda x: 0. if x in ('null', '', None) else float(x)
CAR = ['伸縮ガラスクリーナー', 'W固定', 'ワイド水切りワイパー', 'サンバイザー', 'レインガード', 'ドアポケット', 'トランクセンサーライト', '油膜', 'ヘッドレスト', '洗車', 'ドアクッション', 'マルチクリップ', '4-in-1', 'ヒートシート', '凍結防止', 'シートボックス', '収納シートポケット', 'リフレッシュツール', 'フック']
isc = lambda c: any(k in c for k in CAR)
nov = rows('meta_age_all_1102_1122_raw.json'); gl = rows('meta_glass_age_1123_1221_raw.json'); ot = rows('meta_others_age_1208_1221_raw.json')
def agg(rs, days, cond):
    a = collections.Counter()
    for r in rs:
        if cond(r):
            c = r.get('adcampaign_name', '伸縮ガラスクリーナー')
            a[(c, 'imp')] += F(r['impressions']) / days; a[(c, 'cost')] += F(r['cost']) / days
    return a
out = []; O = out.append
for lab, cond in (('男性45歳以上', lambda r: r['gender'] == 'male' and r['age'] in ('45-54', '55-64', '65+')), ('全部', lambda r: True)):
    N = agg(nov, 21, cond); X = agg(ot, 14, cond); G = agg([r for r in gl if r['date'] >= '2026-12-08'], 14, cond)
    for k, v in G.items(): X[k] = v
    def tot(a, f): return {q: sum(v for (c, t), v in a.items() if t == q and f(c)) for q in ('imp', 'cost')}
    g1, g2 = tot(N, lambda c: c == '伸縮ガラスクリーナー'), tot(X, lambda c: c == '伸縮ガラスクリーナー')
    o1, o2 = tot(N, lambda c: isc(c) and c != '伸縮ガラスクリーナー'), tot(X, lambda c: isc(c) and c != '伸縮ガラスクリーナー')
    a1, a2 = tot(N, lambda c: True), tot(X, lambda c: True)
    n1 = len({c for (c, t) in N if isc(c) and N[(c, 'cost')] >= 1000}); n2 = len({c for (c, t) in X if isc(c) and X[(c, 'cost')] >= 1000})
    O(f"■ {lab}（1日あたり・11/2〜11/22 → 12/8〜12/21）")
    O(f"  伸縮ガラスクリーナー: 表示 {g1['imp']:,.0f} → {g2['imp']:,.0f}・広告費 {g1['cost']:,.0f} → {g2['cost']:,.0f}円")
    O(f"  車・掃除のほかの広告: 表示 {o1['imp']:,.0f} → {o2['imp']:,.0f}・広告費 {o1['cost']:,.0f} → {o2['cost']:,.0f}円｜1日1,000円以上使った車・掃除の広告 {n1} → {n2}本")
    O(f"  LOOTY の広告全部: 表示 {a1['imp']:,.0f} → {a2['imp']:,.0f}・広告費 {a1['cost']:,.0f} → {a2['cost']:,.0f}円")
open('ownads_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
