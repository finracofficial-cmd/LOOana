# -*- coding: utf-8 -*-
# 12/22 16時台: 12/21〜22 の落ち込みが、どの広告・時間・端末・入口・地域に寄っているか（比べる元 12/08〜12/20・12/14 を除く）
import json, math, collections
S = json.load(open('shop_sessions_raw.json')); S = S.get('data', S)
def R(k): return S[k]['tableData']['rows']
I = lambda r: [int(r['sessions']), int(r['sessions_with_cart_additions']), int(r.get('sessions_that_reached_checkout') or 0), int(r['sessions_that_completed_checkout'])]
out = []
def p(*a): out.append(' '.join(str(x) for x in a))
def le(k, m): return sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
NEW = {'2026-12-21', '2026-12-22'}
def cmpby(k, key, label, base0='2026-12-08', minv=40):
    a = collections.defaultdict(lambda: [0]*4); b = collections.defaultdict(lambda: [0]*4)
    for r in R(k):
        if r['day'] < base0 or r['day'] == '2026-12-14': continue
        t = a if r['day'] in NEW else b; n = key(r)
        for i, v in enumerate(I(r)): t[n][i] += v
    p(f"■ {label}（12/21〜22 途中 ↔ {base0[5:]}〜12/20）")
    T = [sum(v[i] for v in a.values()) for i in range(4)]; B = [sum(v[i] for v in b.values()) for i in range(4)]
    p(f"  全体 来訪 {T[0]}・カート {T[1]}（{T[1]/T[0]:.1%}｜前 {B[1]/B[0]:.1%}）・買った {T[3]}（前の割合なら {T[0]*B[3]/B[0]:.1f}）")
    # 顔ぶれだけが変わった場合の見込み
    exp_c = exp_b = 0
    for n, v in a.items():
        w = b.get(n)
        rc, rb = (w[1]/w[0], w[3]/w[0]) if w and w[0] >= minv else (B[1]/B[0], B[3]/B[0])
        exp_c += v[0]*rc; exp_b += v[0]*rb
    p(f"  同じ顔ぶれの前の割合なら カート {exp_c:.1f}・買った {exp_b:.1f}（顔ぶれが変わった分は 買った {exp_b-T[0]*B[3]/B[0]:+.1f}件）")
    for n, v in sorted(a.items(), key=lambda x: -x[1][0])[:12]:
        w = b.get(n, [0]*4)
        p(f"    {n}: 来訪 {v[0]}・カート {v[1]}・買った {v[3]}｜前 {w[0]}・{w[1]/max(1,w[0]):.1%}・{100*w[3]/max(1,w[0]):.1f}件/100人" + (f"・見込み カート {v[0]*w[1]/w[0]:.1f}・買った {v[0]*w[3]/w[0]:.1f}" if w[0] else ''))
AD = {'52565416390412': '主 広告A', '52590122221812': '主 広告C', '52574893796212': 'sabu 広告A', '52593676978812': 'sabu 3 広告A'}
print(R('gu')[0])
ids = collections.Counter()
for r in R('gu'): ids[(r['utm_campaign'], r['utm_content'])] += int(r['sessions'])
for k, v in ids.most_common(20): p('   印', k, v)
def adn(r):
    c, u = r['utm_campaign'], r['utm_content']
    if u in AD: return AD[u]
    if c == '52565416390612': return f'伸縮ガラスクリーナーの広告（{u}）'
    if c == '6966272711008': return 'カタログ全部（テスト）'
    if not c: return '印なし'
    return 'ほかの広告'
cmpby('gu', adn, '広告ごと')
print(R('gh')[0], R('go')[0])
cmpby('go', lambda r: f"{r['session_device_os']}・{r['referrer_name']}", '端末・入口ごと')
cmpby('gr', lambda r: r['session_region'], '地域ごと', minv=40)
# 時間ごと（12/19〜）
h = collections.defaultdict(lambda: collections.defaultdict(lambda: [0]*4))
for r in R('gh'):
    b = int(r['hour_of_day']); z = '0〜8時台' if b <= 8 else ('9〜17時台' if b <= 17 else '18〜23時台')
    for i, v in enumerate(I(r)): h[r['day']][z][i] += v
p('■ 時間帯ごと（来訪・カート・買った）')
for d in sorted(h): p('  ' + d[5:] + ' ' + '｜'.join(f"{z} {h[d][z][0]}・{h[d][z][1]}・{h[d][z][3]}" for z in ('0〜8時台', '9〜17時台', '18〜23時台')))
open('where_1222.txt', 'w', encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
