# -*- coding: utf-8 -*-
"""12/21 ユーザー「動かさないもの…変えなくていいの？／ガラスクリーナーはそれぞれのパフォーマンスどうなのよ／インソールは各広告継続？なんで？」
保存済みの data/daily だけで、広告セット・広告ごとに 広告費・クリック・1人呼ぶ値段・3秒まで見た・見た人が押す・印つきの注文・倍率（印つき・原価は商品の単価）を並べる。"""
import csv, collections
R = '/home/user/LOOana/data/daily/'
V = list(csv.DictReader(open(R + 'daily_ad_video.csv', encoding='utf-8')))
U = list(csv.DictReader(open(R + 'daily_utm_content.csv', encoding='utf-8')))
def row(label, ids, d0, d1, cost_unit, price):
    c = i = k = v = 0.0
    for r in V:
        if r['ad_id'] in ids and d0 <= r['date'] <= d1:
            c += float(r['cost'] or 0); i += float(r['imp'] or 0); k += float(r['link_clicks'] or 0); v += float(r['video_3s'] or 0)
    o = 0; s = 0.0; it = 0
    for r in U:
        if r['utm_content'] in ids and d0 <= r['date'] <= d1:
            o += int(r['orders']); s += float(r['gross']) - float(r['disc']); it += int(float(r['items'] or 0))
    gp = s - it * cost_unit
    rt = gp / c if c else 0
    return f"{label}｜{d0[5:]}〜{d1[5:]}｜広告費 {c:,.0f}・クリック {k:.0f}・1人 {c/k if k else 0:.0f}円・3秒まで見た {v/i if i else 0:.1%}・見た人が押す {k/v if v else 0:.1%}・印つき {o}注文 {it}個 売上 {s:,.0f}・倍率 {rt:.2f}・利益 {gp-c:+,.0f}"
out = []
G = {'主': {'52565416390412', '52590122221812'}, 'sabu': {'52574893796212'}, 'sabu 3': {'52593676978812'}}
out.append('■ 伸縮ガラスクリーナー（原価 988円・印つきの注文だけ＝印の無い注文・カタログ経由は入らない）')
for lab, ids in G.items():
    for d0, d1 in (('2026-12-14', '2026-12-20'), ('2026-12-19', '2026-12-20'), ('2026-12-20', '2026-12-20'), ('2026-12-19', '2026-12-19')):
        if lab == 'sabu 3' and d0 < '2026-12-19': continue
        out.append('  ' + row(lab, ids, d0, d1, 988, 3980))
    out.append('')
out.append('■ 快適マジックインソール v4-2（原価 677円）')
for lab, ids in {'広告B': {'52592594340212'}, '広告C': {'52593663466412'}, '広告A（12/13〜12/13 停止済み）': {'52592575454012'}}.items():
    for d0, d1 in (('2026-12-13', '2026-12-20'), ('2026-12-19', '2026-12-20')):
        out.append('  ' + row(lab, ids, d0, d1, 677, 3980))
out.append('')
out.append('■ 電動スピンスクラバー（原価 2,605円）')
out.append('  ' + row('広告A', {'52593798792412'}, '2026-12-19', '2026-12-20', 2605, 7980))
out.append('■ 高見えレザードアポケット v2（原価 666円）')
for lab, ids in {'広告A': {'52592748447212'}, '広告B': {'52593667485212'}}.items():
    out.append('  ' + row(lab, ids, '2026-12-14', '2026-12-20', 666, 3980))
open('q_1221.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
