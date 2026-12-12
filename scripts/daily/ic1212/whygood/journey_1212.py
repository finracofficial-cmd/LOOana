# -*- coding: utf-8 -*-
"""12/12 17時台 ユーザー「なんで今日は偶然では考えられないくらいいいの？」: 前の日までに来ていた人（先送りの分）が今日買ったのか、を注文ごとの「最初の来訪から購入までの日数」で確かめる。
入力: j_d1212.json・j_d1209.json・j_d1206.json（orders の customerJourneySummary { ready daysToConversion customerOrderIndex momentsCount }・1日ずつ・17:2x 取得。12/12 は途中）。
daysToConversion は当日が 1（最小値）。2 以上＝前の日までに最初の来訪があった注文。数字はこのスクリプトに書かない。"""
import json, math, os, collections
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D = {}
for f in ('j_d1204_1206', 'j_d1207_1209', 'j_d1210_1212'):
    for k, v in json.load(open(f + '.json'))['data'].items():
        assert not v['pageInfo']['hasNextPage'], k
        D['2026-12-' + k[3:]] = [n['customerJourneySummary'] for n in v['nodes']]
out = []
def pr(s=''): print(s); out.append(s)
def stat(rows):
    r = [x for x in rows if x and x['daysToConversion'] is not None]
    n = len(r)
    return dict(all=len(rows), n=n, later=sum(1 for x in r if x['daysToConversion'] >= 2), d24=sum(1 for x in r if 2 <= x['daysToConversion'] <= 4),
                multi=sum(1 for x in r if x['momentsCount']['count'] >= 2), rep=sum(1 for x in rows if x and (x['customerOrderIndex'] or 1) >= 2))
pr('■ 日ごと: 注文｜最初の来訪が前の日まで（2日以上）｜うち 2〜4日前｜来訪が2回以上｜2回目以降の客')
for d in sorted(D):
    s = stat(D[d]); pr(f"  {d[5:]}: {s['all']}件｜{s['later']}件（{s['later']/s['n']:.0%}）｜{s['d24']}件｜{s['multi']}件（{s['multi']/s['n']:.0%}）｜{s['rep']}件（{s['rep']/s['all']:.0%}）")
def pool(ds):
    rows = [x for d in ds for x in D[d]]; return stat(rows)
base = pool(['2026-12-04', '2026-12-05', '2026-12-06', '2026-12-07', '2026-12-08']); bad = pool(['2026-12-09', '2026-12-10', '2026-12-11']); t = stat(D['2026-12-12'])
pge = lambda k, l: 1 - sum(math.exp(-l + x * math.log(l) - math.lgamma(x + 1)) for x in range(k))
ple = lambda k, l: sum(math.exp(-l + x * math.log(l) - math.lgamma(x + 1)) for x in range(k + 1))
pr('')
pr('■ まとめ（12/04〜08 の5日｜悪かった3日 12/09〜11｜今日 12/12 途中）')
for name, key, den in (('最初の来訪が前の日まで', 'later', 'n'), ('うち 2〜4日前', 'd24', 'n'), ('来訪が2回以上', 'multi', 'n'), ('2回目以降の客', 'rep', 'all')):
    pb = base[key] / base[den]; e = pb * t[den]
    pr(f"  {name}: {base[key]}/{base[den]}（{pb:.1%}）｜{bad[key]}/{bad[den]}（{bad[key]/bad[den]:.1%}）｜{t[key]}/{t[den]}（{t[key]/t[den]:.1%}）→ 5日の割合なら今日 {e:.1f}件・{t[key]}件以上 {pge(t[key], e):.0%}・以下 {ple(t[key], e):.0%}")
pr('')
same_t = t['n'] - t['later']; same_b = (base['n'] - base['later']) / 5
pr(f"■ 当日に初めて来て買った注文: 今日（途中）{same_t}件｜12/04〜08 の1日平均 {same_b:.1f}件（終日）｜悪かった3日の1日平均 {(bad['n'] - bad['later']) / 3:.1f}件（終日）")
pr(f"  前の日までに来ていた人の注文: 今日（途中）{t['later']}件｜12/04〜08 の1日平均 {base['later'] / 5:.1f}件｜悪かった3日の1日平均 {bad['later'] / 3:.1f}件")
open('journey_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
