# -*- coding: utf-8 -*-
"""12/04 ユーザー「ガラスクリーナーどっちをどの程度下げる？」: 伸縮ガラスクリーナーの広告セット別（主＝伸縮ガラスクリーナー／sabu）の Meta の数字。
入力: o1203/ad_level_1026_1203.txt（広告別 日別）・o11xx〜o1203/ad_purchase_*.txt（広告別の Meta 購入・11/15〜12/03。後の日のファイル＝確定値で上書き）。Shopify の注文は広告セットに分けられない"""
import collections, glob, math
R = '/home/user/LOOana/'
A = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0])); PU = collections.defaultdict(dict)
for l in open(R + 'scripts/daily/o1203/ad_level_1026_1203.txt'):
    if l[0] == '#': continue
    d, c, a_, ad, cost, imp, clk = l.strip().split(','); x = A[(a_, ad)][d]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
for f in sorted(glob.glob(R + 'scripts/daily/o1*/ad_purchase_*.txt')):
    for l in open(f):
        if l[0] == '#': continue
        p = l.strip().split(',')
        if len(p) == 8: PU[(p[2], p[3])][p[0]] = int(p[7])
days = sorted({d for v in A.values() for d in v}); rng = lambda a, b: [d for d in days if a <= d <= b]
out = []
def P(x=''): print(x); out.append(x)
def st(adsets, ds, ads=None):
    t = [0, 0, 0, 0]
    for (a_, ad), v in A.items():
        if a_ not in adsets or (ads and ad not in ads): continue
        for d in ds:
            x = v.get(d, [0, 0, 0]); t[0] += x[0]; t[1] += x[1]; t[2] += x[2]; t[3] += PU[(a_, ad)].get(d, 0)
    return t
def ln(lab, t, n):
    lo = t[3] - 2 * math.sqrt(t[3]) if t[3] else 0; hi = t[3] + 2 * math.sqrt(t[3])
    return f"{lab}: 広告費 {t[0]:,}（{t[0]/n:,.0f}/日）・CPM {t[0]/t[1]*1000:,.0f}・クリック率 {t[2]/t[1]:.2%}・クリック1回 {t[0]/t[2]:.0f}円・Meta 購入 {t[3]}・1万円あたり {t[3]/t[0]*10000:.2f}（ぶれ {lo/t[0]*10000:.2f}〜{hi/t[0]*10000:.2f}）・購入÷クリック {t[3]/t[2]:.2%}"
P('■ 伸縮ガラスクリーナー: 広告セット別（Meta の購入は 11/15〜）。主＝広告A・B・C（B は 12/02 停止・C は 12/02 から）／sabu＝広告A（別の動画）')
for lab, ds in (('11/15〜11/21', rng('2026-11-15', '2026-11-21')), ('11/22〜11/28', rng('2026-11-22', '2026-11-28')), ('11/29〜12/03（5日）', rng('2026-11-29', '2026-12-03')), ('直近7日 11/27〜12/03', rng('2026-11-27', '2026-12-03')), ('直近14日 11/20〜12/03', rng('2026-11-20', '2026-12-03')), ('直近3日 12/01〜12/03', rng('2026-12-01', '2026-12-03'))):
    P(f"  {lab}")
    P('    ' + ln('主', st(('伸縮ガラスクリーナー',), ds), len(ds))); P('    ' + ln('sabu', st(('伸縮ガラスクリーナー sabu',), ds), len(ds)))
P('  日ごと（主: 広告費・クリック1回・Meta 購入｜sabu: 同じ）:')
for d in rng('2026-11-24', '2026-12-03'):
    m = st(('伸縮ガラスクリーナー',), [d]); s_ = st(('伸縮ガラスクリーナー sabu',), [d]); P(f"    {d[5:]}: 主 {m[0]:,}・{m[0]/m[2]:.0f}円・{m[3]}｜sabu {s_[0]:,}・{s_[0]/s_[2]:.0f}円・{s_[3]}")
P('  主の中（12/02〜12/03）: ' + '・'.join(ln(f"広告{ad}", st(('伸縮ガラスクリーナー',), rng('2026-12-02', '2026-12-03'), (ad,)), 2) for ad in ('A', 'C')))
open(R + 'scripts/daily/ic1204/cpc/glass_adset_1204.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
