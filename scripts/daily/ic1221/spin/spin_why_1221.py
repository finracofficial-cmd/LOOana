# 12/21 10時台 ユーザー「すぴんはMETAがターゲットをしぼれてきたからってことかな？」
# 電動スピンスクラバーの 12/19〜12/21（途中）を、配信面・年代×性別で分ける
import json, collections, math
def rows(f):
    t = json.load(open(f))['data']['data'].splitlines()
    head = t[0].split('{')[1].split('}')[0].split(',')
    out = []
    for l in t[1:]:
        v = l.strip().split(',')
        d = dict(zip(head, v))
        for k in ('cost', 'impressions', 'link_clicks', 'action_video_view'):
            d[k] = 0 if d[k] == 'null' else float(d[k])
        out.append(d)
    return out
P = rows('spin_place_1219_1221_raw.json'); A = rows('spin_agegender_1219_1221_raw.json')
out = []
def agg(rs, key):
    g = collections.defaultdict(lambda: [0, 0, 0, 0])
    for r in rs:
        k = key(r); a = g[k]
        a[0] += r['cost']; a[1] += r['impressions']; a[2] += r['link_clicks']; a[3] += r['action_video_view']
    return g
def line(lab, a, tot=None):
    c, i, k, v = a
    s = f"{lab}: 広告費 {c:,.0f}" + (f"（{c/tot:.0%}）" if tot else '') + f"・表示 {i:,.0f}・クリック {k:.0f}"
    if i: s += f"・1,000回 {c/i*1000:,.0f}円・クリック率 {k/i:.2%}"
    if k: s += f"・1人 {c/k:,.0f}円"
    if v: s += f"・3秒 {v/i:.1%}・見た人が押す {k/v:.1%}"
    return s
days = ['2026-12-19', '2026-12-20', '2026-12-21']
out.append('■ 日ごと（全体／Threads を除く／Threads）')
for d in days:
    rs = [r for r in P if r['date'] == d]
    tot = sum(r['cost'] for r in rs)
    out.append(line(d + ' 全体', agg(rs, lambda r: 0)[0]))
    out.append(line('  Threads を除く', agg([r for r in rs if r['publisher_platform'] != 'threads'], lambda r: 0)[0], tot))
    out.append(line('  Threads', agg([r for r in rs if r['publisher_platform'] == 'threads'], lambda r: 0)[0], tot))
out.append('')
out.append('■ 配信面ごと（日ごと）')
for d in days:
    rs = [r for r in P if r['date'] == d]; tot = sum(r['cost'] for r in rs)
    g = agg(rs, lambda r: r['publisher_platform'] + '/' + r['platform_position'])
    out.append(d)
    for k, a in sorted(g.items(), key=lambda x: -x[1][0]):
        if a[0] >= 100: out.append('  ' + line(k, a, tot))
out.append('')
def age2(r):
    a = r['age']
    return ('女性' if r['gender'] == 'female' else '男性' if r['gender'] == 'male' else '不明') + ('45歳以上' if a in ('45-54', '55-64', '65+') else '44歳以下')
out.append('■ 年代×性別（4つ）の広告費の割合とクリック')
for d in days:
    rs = [r for r in A if r['date'] == d]; tot = sum(r['cost'] for r in rs)
    g = agg(rs, age2); out.append(d)
    for k in ('女性45歳以上', '男性45歳以上', '女性44歳以下', '男性44歳以下'):
        out.append('  ' + line(k, g[k], tot))
out.append('')
# 顔ぶれの分 ↔ 同じ区分の中の分（12/20 → 12/21・クリック率）
def ctr_split(d0, d1, key):
    g0 = agg([r for r in A if r['date'] == d0], key); g1 = agg([r for r in A if r['date'] == d1], key)
    i1 = sum(a[1] for a in g1.values())
    ctr0 = sum(a[2] for a in g0.values()) / sum(a[1] for a in g0.values())
    ctr1 = sum(a[2] for a in g1.values()) / i1
    mix = sum((g1[k][1] / i1) * (g0[k][2] / g0[k][1]) for k in g1 if g0[k][1]) / ctr0
    return ctr0, ctr1, mix, ctr1 / ctr0 / mix
key = lambda r: r['age'] + r['gender']
c0, c1, mix, within = ctr_split('2026-12-20', '2026-12-21', key)
out.append(f'■ 12/20 → 12/21 のクリック率 {c0:.2%} → {c1:.2%}（×{c1/c0:.2f}）＝ 年代×性別の顔ぶれの分 ×{mix:.2f} × 同じ区分の中 ×{within:.2f}')
# 配信面でも同じ分け方
def ctr_split_p(d0, d1):
    k = lambda r: r['publisher_platform'] + r['platform_position']
    g0 = agg([r for r in P if r['date'] == d0], k); g1 = agg([r for r in P if r['date'] == d1], k)
    i1 = sum(a[1] for a in g1.values())
    ctr0 = sum(a[2] for a in g0.values()) / sum(a[1] for a in g0.values()); ctr1 = sum(a[2] for a in g1.values()) / i1
    mix = sum((g1[x][1] / i1) * (g0[x][2] / g0[x][1]) for x in g1 if g0[x][1]) / ctr0
    return mix, ctr1 / ctr0 / mix
mp, wp = ctr_split_p('2026-12-20', '2026-12-21')
out.append(f'  配信面で分けると: 配信面の顔ぶれの分 ×{mp:.2f} × 同じ配信面の中 ×{wp:.2f}')
# Threads を除いたクリック率の差は偶然か（2つの割合の差）
def nonth(d):
    rs = [r for r in P if r['date'] == d and r['publisher_platform'] != 'threads']
    return sum(r['link_clicks'] for r in rs), sum(r['impressions'] for r in rs)
k0, n0 = nonth('2026-12-20'); k1, n1 = nonth('2026-12-21')
p = (k0 + k1) / (n0 + n1); z = (k1 / n1 - k0 / n0) / math.sqrt(p * (1 - p) * (1 / n0 + 1 / n1))
out.append(f'  Threads を除くクリック率 12/20 {k0:.0f}/{n0:.0f} = {k0/n0:.2%} → 12/21 {k1:.0f}/{n1:.0f} = {k1/n1:.2%}（z {z:+.1f}）')
open('spin_why_1221.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
