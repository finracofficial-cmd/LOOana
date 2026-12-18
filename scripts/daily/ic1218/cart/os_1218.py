# 12/18 20:5x 続き: 広告から来た人（paid）を iPhone（iOS）と Android に分け、日ごと・時間ごと・ページごとにカートに入れる割合を見る。
# 12/15 17:26 に追従バーの③（口コミのタブ・パソコンにもバー）と 16:07 に安心の4項目を入れたので、その前後で分ける。
import json, collections, math
D = json.load(open('shop_os_2050_raw.json'))['data']
def ptail_le(k, lam):
    s, t = 0.0, math.exp(-lam)
    for i in range(k + 1): s += t; t *= lam / (i + 1)
    return s
out = []
day = collections.defaultdict(dict)
for r in D['dos']['tableData']['rows']:
    day[r['day']][r['session_device_os']] = [int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_completed_checkout'])]
out.append('■ 広告から来た人・日ごと（来訪｜カート｜割合｜購入）iPhone ↔ Android')
for d in sorted(day):
    i = day[d].get('iOS', [0, 0, 0]); a = day[d].get('Android', [0, 0, 0])
    out.append(f"{d[5:]} iPhone {i[0]}｜{i[1]}｜{i[1]/i[0]:.1%}｜{i[2]}　Android {a[0]}｜{a[1]}｜{(a[1]/a[0] if a[0] else 0):.1%}｜{a[2]}")
def agg(lo, hi, os_):
    s = [day[d].get(os_, [0, 0, 0]) for d in day if lo <= d <= hi]
    return [sum(x[k] for x in s) for k in range(3)]
for lab, lo, hi in [('11/27〜12/14', '2026-11-27', '2026-12-14'), ('12/16〜12/18', '2026-12-16', '2026-12-18')]:
    i = agg(lo, hi, 'iOS'); a = agg(lo, hi, 'Android')
    out.append(f"{lab}: iPhone {i[1]}/{i[0]}＝{i[1]/i[0]:.2%}（購入 {i[2]/i[0]:.2%}）・Android {a[1]}/{a[0]}＝{a[1]/a[0]:.2%}（購入 {a[2]/a[0]:.2%}）")
iA = agg('2026-11-27', '2026-12-14', 'iOS'); iC = agg('2026-12-16', '2026-12-18', 'iOS')
aA = agg('2026-11-27', '2026-12-14', 'Android'); aC = agg('2026-12-16', '2026-12-18', 'Android')
lam = iC[0] * iA[1] / iA[0]; lamA = aC[0] * aA[1] / aA[0]
out.append(f"12/16〜12/18 の iPhone: カート {iC[1]}（前の割合なら {lam:.1f}・この数以下 {ptail_le(iC[1], lam):.2%}）／Android: {aC[1]}（{lamA:.1f}・{ptail_le(aC[1], lamA):.0%}）")
# 時間ごと（12/14〜12/16）: 12/15 17:26 の前後
H = collections.defaultdict(dict)
for r in D['hos']['tableData']['rows']:
    H[r['hour']][r['session_device_os']] = [int(r['sessions']), int(r['sessions_with_cart_additions'])]
def hwin(lo, hi, os_):
    s = [H[h].get(os_, [0, 0]) for h in H if lo <= h < hi]
    return [sum(x[0] for x in s), sum(x[1] for x in s)]
out.append('\n■ 12/15 夕方の前後（広告から来た人・来訪｜カート｜割合）')
cuts = [('12/14 0時〜12/15 16時台', '2026-12-14T00', '2026-12-15T17'), ('12/15 17時台', '2026-12-15T17', '2026-12-15T18'),
        ('12/15 18時〜12/16 23時台', '2026-12-15T18', '2026-12-17T00')]
ks = sorted(H)
print(ks[:2], ks[-2:])
for lab, lo, hi in cuts:
    i = hwin(lo, hi, 'iOS'); a = hwin(lo, hi, 'Android')
    out.append(f"{lab}: iPhone {i[0]}｜{i[1]}｜{(i[1]/i[0] if i[0] else 0):.1%}　Android {a[0]}｜{a[1]}｜{(a[1]/a[0] if a[0] else 0):.1%}")
# ページ×端末
def pos(a):
    m = {}
    for r in D[a]['tableData']['rows']:
        m[(r['session_device_os'], r['landing_page_path'])] = (int(r['sessions']), int(r['sessions_with_cart_additions']))
    return m
PA, PC = pos('posA'), pos('posC')
NAME = {'washable-reusable-fuzz-remover': 'ナノガラス脱毛パッド', 'nano-fine-fiber-defogging': '伸縮ガラスクリーナー',
        'vacuum-adsorption-car-mobile': 'W固定スマホ車載ホルダー', 'portable-small-wireless-mini-dust': '4-in-1マルチクリーナー',
        'high-end-nose-massager': 'スマートノーズEMS美顔器', 'soft-silicone-car-squeegee': 'ワイド水切りワイパー',
        'soft-super-sports-shock': '快適マジックインソール', 'waterproof-film-for-car': 'クリアビューレインガードフィルム',
        'vehicle-mounted-storage': '（door storage）', 'car-day-and-night-sun-goggles': '2WAY防眩サンバイザー'}
def nm(p):
    for k, v in NAME.items():
        if k in p: return v
    return p[:45]
out.append('\n■ ページ×端末（広告から来た人・11/27〜12/14 → 12/15〜12/18・来訪｜カート｜割合・見込みとこの数以下）')
for (os_, p), c in sorted(PC.items(), key=lambda kv: -kv[1][0])[:16]:
    if os_ not in ('iOS', 'Android'): continue
    a = PA.get((os_, p), (0, 0))
    if not a[0]: continue
    lam = c[0] * a[1] / a[0]
    out.append(f"{nm(p)}・{'iPhone' if os_=='iOS' else 'Android'}: {a[0]}｜{a[1]}｜{a[1]/a[0]:.1%} → {c[0]}｜{c[1]}｜{c[1]/c[0]:.1%}（見込み {lam:.1f}・以下 {ptail_le(c[1], lam):.1%}）")
open('os_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
