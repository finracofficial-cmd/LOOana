# -*- coding: utf-8 -*-
"""12/21 ユーザー「ナノガラスの失速は改善したい。何が原因でどう対処するべきだ」
保存済みの data/daily だけ。ナノガラス脱毛パッド２ の広告A（6982375685008）と 冬テスト（52591064841012）を、
見せる値段（1,000回）・クリック率（＝3秒まで見た × 見た人が押す）・来た100人の注文（印つき）・1注文の粗利 に分け、
倍率（印つき＝粗利 ÷ 広告費）の変化をどれで説明できるかを並べる。原価は1個 750円で置いた（色で 740〜757円）"""
import csv, math, collections, datetime
R = '/home/user/LOOana/data/daily/'
IDS = {'6982375685008': 'A', '52591064841012': '冬'}
V = collections.defaultdict(lambda: [0.0] * 4)
for r in csv.DictReader(open(R + 'daily_ad_video.csv', encoding='utf-8')):
    if r['ad_id'] in IDS:
        a = V[(r['date'], IDS[r['ad_id']])]; a[0] += float(r['cost'] or 0); a[1] += float(r['imp'] or 0); a[2] += float(r['link_clicks'] or 0); a[3] += float(r['video_3s'] or 0)
U = collections.defaultdict(lambda: [0, 0.0, 0])
for r in csv.DictReader(open(R + 'daily_utm_content.csv', encoding='utf-8')):
    if r['utm_content'] in IDS:
        u = U[(r['date'], IDS[r['utm_content']])]; u[0] += int(r['orders']); u[1] += float(r['gross']) - float(r['disc']); u[2] += int(float(r['items'] or 0))
def agg(d0, d1, who):
    c = i = k = v = 0.0; o = 0; s = 0.0; it = 0
    d = datetime.date.fromisoformat(d0)
    while d.isoformat() <= d1:
        for w in who:
            x = V[(d.isoformat(), w)]; c += x[0]; i += x[1]; k += x[2]; v += x[3]
            y = U[(d.isoformat(), w)]; o += y[0]; s += y[1]; it += y[2]
        d += datetime.timedelta(1)
    gp = s - it * 750
    return dict(c=c, i=i, k=k, v=v, o=o, s=s, gp=gp, cpm=c / i * 1000 if i else 0, ctr=k / i if i else 0, v3=v / i if i else 0, push=k / v if v else 0,
                cpc=c / k if k else 0, opc=o / k if k else 0, gpo=gp / o if o else 0, ratio=gp / c if c else 0)
def line(lab, x):
    return (f"{lab}｜広告費/日 {x['c']/x['n']:,.0f}・1,000回 {x['cpm']:,.0f}円・クリック率 {x['ctr']:.2%}（3秒まで見た {x['v3']:.1%}×見た人が押す {x['push']:.1%}）・1人 {x['cpc']:.0f}円・"
            f"来た100人の注文 {x['opc']*100:.2f}件（{x['o']}注文/{x['k']:.0f}クリック）・1注文の粗利 {x['gpo']:,.0f}・倍率（印つき）{x['ratio']:.2f}")
out = ['# ナノガラス脱毛パッド２ の広告A（と冬テスト）を時期ごとに。印つきの注文だけ（印の無い注文・カタログ経由は入らない＝商品全体の倍率より低く出る）', '']
W = [('2026-11-02', '2026-11-15'), ('2026-11-16', '2026-11-29'), ('2026-11-30', '2026-12-06'), ('2026-12-07', '2026-12-13'), ('2026-12-14', '2026-12-20')]
res = {}
for who, lab in ((['A'], '広告A'), (['冬'], '冬テスト')):
    out.append(f'■ {lab}')
    for d0, d1 in W:
        if lab == '冬テスト' and d1 < '2026-12-07': continue
        x = agg(d0, d1, who); x['n'] = (datetime.date.fromisoformat(d1) - datetime.date.fromisoformat(d0)).days + 1
        res[(lab, d0)] = x; out.append('  ' + line(f'{d0[5:]}〜{d1[5:]}', x))
    out.append('')
# 分解: 11/16〜11/29（ふつうの時期）→ 12/14〜12/20
a, b = res[('広告A', '2026-11-16')], res[('広告A', '2026-12-14')]
f = lambda k: b[k] / a[k]
out.append('■ 広告A: 11/16〜11/29 → 12/14〜12/20 の倍率の変化の分け方（掛け算）')
out.append(f"  倍率 ×{f('ratio'):.2f} ＝ 1注文の粗利 ×{f('gpo'):.2f} × 来た人の注文 ×{f('opc'):.2f} ÷ 1人呼ぶ値段 ×{f('cpc'):.2f}（見せる値段 ×{f('cpm'):.2f} ÷ クリック率 ×{f('ctr'):.2f}〔3秒 ×{f('v3'):.2f}・押す ×{f('push'):.2f}〕）")
exp = a['opc'] * b['k']; z = (b['o'] - exp) / math.sqrt(exp)
out.append(f"  来た人の注文: 前の割合なら {exp:.1f}件 → 実際 {b['o']}件（z {z:+.1f}）")
out.append('')
out.append('■ 日ごと（12/06〜12/20）: 広告A ｜ 冬テスト')
d = datetime.date(2026, 12, 6)
while d <= datetime.date(2026, 12, 20):
    ds = d.isoformat(); row = []
    for w in ('A', '冬'):
        x = agg(ds, ds, [w])
        row.append(f"{w} 広告費 {x['c']:,.0f}・1人 {x['cpc']:.0f}円・クリック率 {x['ctr']:.2%}・{x['o']}注文/{x['k']:.0f}クリック（{x['opc']*100:.1f}件）・倍率 {x['ratio']:.2f}")
    out.append(f"  {ds[5:]}（{'月火水木金土日'[d.weekday()]}）｜" + ' ｜ '.join(row)); d += datetime.timedelta(1)
open('nano_1221.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
