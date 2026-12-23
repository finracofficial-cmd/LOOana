# -*- coding: utf-8 -*-
# 夜の落ち込みはどのページか・後日戻って買う人は週明けにいつも減るのか
import json, math
D = json.load(open('night_lp_raw.json'))['data']; out = []; P = lambda s: out.append(s)
assert D['shop']['primaryDomain']['host'].endswith('looty-japan.com')
le = lambda k, m: sum(math.exp(-m+i*math.log(m)-math.lgamma(i+1)) for i in range(k+1)) if m > 0 else 1.0
def T(k):
    assert not D[k]['parseErrors']
    return {r['landing_page_path']: [int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_reached_checkout']), int(r['sessions_that_completed_checkout'])] for r in D[k]['tableData']['rows']}
N = {'washable-reusable': 'ナノガラス脱毛パッド', 'high-end-nose': 'スマートノーズEMS美顔器', 'vacuum-adsorption': 'W固定スマホ車載ホルダー', 'portable-small-wireless': '4-in-1マルチクリーナー', 'nano-fine-fiber': '伸縮ガラスクリーナー', 'anti-freeze-glass': '油膜除去＆撥水ガラスクリーナー', 'solar-powered': 'ソーラー充電式トランクセンサーライト', 'soft-silicone': 'ワイド水切りワイパー', 'soft-super': '快適マジックインソール', 'waterproof-film': 'クリアビューレインガードフィルム', 'vehicle-mounted-storage': '高見えレザードアポケット', 'car-day-and-night': '2WAY防眩サンバイザー'}
def g(t):
    r = {}
    for p, v in t.items():
        n = next((x for k, x in N.items() if k in p), 'そのほか')
        r[n] = [a+b for a, b in zip(r.get(n, [0]*4), v)]
    return r
na, nb, da, db = (g(T(k)) for k in ('na', 'nb', 'da', 'db'))
for lab, a, b in (('夜 20〜23時台', na, nb), ('0〜19時台', da, db)):
    P(f'■ {lab}: 11/30〜12/16 → 12/17〜22'); tot = [0]*5; TB = [sum(v[i] for v in b.values()) for i in range(4)]
    for n, v in sorted(a.items(), key=lambda x: -x[1][0]):
        w = b.get(n) or [0]*4
        ref = w if w[0] >= 150 else TB
        m, mc = v[0]*ref[3]/ref[0], v[0]*ref[1]/ref[0]
        P(f"  {n}: {w[0]:,}人 CVR {w[3]/max(1,w[0]):.1%} カート {w[1]/max(1,w[0]):.1%} → {v[0]:,}人 CVR {v[3]/v[0]:.1%} カート {v[1]/v[0]:.1%}｜購入 見込み {m:.1f}→{v[3]}（以下 {le(v[3], m):.0%}）カート {mc:.1f}→{v[1]}{'（店の平均で見込み）' if ref is TB else ''}")
        for i, x in enumerate((v[0], mc, v[1], m, v[3])): tot[i] += x
    P(f"  合計 {tot[0]:,}人｜カート {tot[1]:.1f}→{tot[2]}（以下 {le(int(tot[2]), tot[1]):.1%}）｜購入 {tot[3]:.1f}→{tot[4]}（以下 {le(int(tot[4]), tot[3]):.1%}）")
    A = [sum(v[i] for v in a.values()) for i in range(4)]
    P(f"  カートのあと買う割合 {TB[3]/TB[1]:.0%} → {A[3]/A[1]:.0%}・決済画面→購入 {TB[3]/TB[2]:.0%} → {A[3]/A[2]:.0%}")
J = {}
for f in ('journey_a_raw.json', 'journey_b_raw.json', 'night_lp_raw.json'):
    for k, v in json.load(open(f))['data'].items():
        if k[0] == 'd' and k[1:].isdigit(): J[k[1:]] = [(n['customerJourneySummary'] or {}).get('daysToConversion') for n in v['nodes']]
P('■ 前の日までに初めて来ていた人の注文（÷その日の注文）')
P('  '+'・'.join(f"{k[:2]}/{k[2:]} {sum((x or 0) > 1 for x in v)}/{len(v)}" for k, v in sorted(J.items())))
for lab, ks in (('月・火（11/24・11/30・12/01・12/07・12/08）', ['1124', '1130', '1201', '1207', '1208']), ('12/21・22', ['1221', '1222']), ('平日ほか（12/02・03・09・15〜18）', ['1202', '1203', '1209', '1215', '1216', '1217', '1218'])):
    n = sum(len(J[k]) for k in ks); m = sum((x or 0) > 1 for k in ks for x in J[k]); P(f'  {lab}: {m}/{n}＝{m/n:.0%}・1日 {m/len(ks):.1f}件')
open('night_lp_1223.txt', 'w', encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
