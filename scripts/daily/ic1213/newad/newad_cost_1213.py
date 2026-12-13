# -*- coding: utf-8 -*-
"""12/13 22時台 ユーザー「サブ2とめたけど、なんで同じような内容、似た広告でそこまでくる単価がたかいの？
もしかして最近広告出したからそもそも高く設定されてる可能性？」
入力: data/daily/daily_ad_video.csv（4/1〜12/12・広告ごと日ごと）
      scripts/daily/ic1213/h22/meta_insole_sabu2_1212_1213_2213_raw.json（12/13 22:13 の取り込み・sabu2 と主の広告A の 12/13）
①足した広告セット（同じ商品）の1人呼ぶ値段を、同じ日の元の広告と「出してからの日数」ごとに比べる
②出してから14日以上続いた広告で、最初の2日と3〜14日目の1人呼ぶ値段を、同じ日の店全体（ほかの広告）でそろえて比べる"""
import csv, json, re, collections, datetime, statistics as st
D = 'scripts/daily/ic1213/newad/'
rows = list(csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8')))
NUM = ('cost', 'imp', 'link_clicks', 'video_3s', 'purchases')
by = collections.defaultdict(lambda: collections.Counter())   # (ad_id, date) -> sums
acct = collections.defaultdict(collections.Counter)            # date -> sums
for r in rows:
    for k in NUM: v = float(r[k] or 0); by[(r['ad_id'], r['date'])][k] += v; acct[r['date']][k] += v
# 12/13 の途中（Meta 22:13）を足す: sabu2 と主の広告A だけ
M = json.load(open('scripts/daily/ic1213/h22/meta_insole_sabu2_1212_1213_2213_raw.json', encoding='utf-8'))['data']['data']
L = M.splitlines(); cols = L[0].split('{')[1].split('}')[0].split(',')
for l in L[1:]:
    r = dict(zip(cols, [x.strip().strip('"') for x in re.findall(r'"[^"]*"|[^,]+', l.strip())]))
    if r['date'] != '2026-12-13' or r['ad_id'] not in ('52592441998612', '52565416390412', '52574893796212'): continue
    f = lambda s: 0.0 if s in ('null', '') else float(s)
    by[(r['ad_id'], r['date'])].update({'cost': f(r['cost']), 'imp': f(r['impressions']), 'link_clicks': f(r['link_clicks']), 'video_3s': f(r['action_video_view'])})
days_of = collections.defaultdict(list)
for (a, d), c in by.items():
    if c['cost'] > 0: days_of[a].append(d)
for a in days_of: days_of[a].sort()
dt = lambda s: datetime.date.fromisoformat(s)
def agg(a, dates):
    t = collections.Counter()
    for d in dates: t.update(by.get((a, d), {}))
    return t
out = []; pr = out.append
BUCKETS = [(1, 2, '1〜2日目'), (3, 7, '3〜7日目'), (8, 14, '8〜14日目'), (15, 28, '15〜28日目'), (29, 56, '29〜56日目')]
PAIRS = [
    ('形状記憶日傘 _同時並行テスト（同じ動画）', '6967753087008', '形状記憶日傘 A', '6964122434808'),
    ('ナノガラス脱毛パッド３ の B - コピー（別の動画）', '52546168699812', 'ナノガラス脱毛パッド２ の A', '6982375685008'),
    ('ナノガラス脱毛パッド３ の D（別の動画）', '52573313685012', 'ナノガラス脱毛パッド２ の A', '6982375685008'),
    ('伸縮ガラスクリーナー sabu の A（別の動画）', '52574893796212', '伸縮ガラスクリーナー（主）の A', '52565416390412'),
    ('W固定スマホ車載ホルダー -sab の B（別の動画）', '52576417698612', 'W固定スマホ車載ホルダー（主）の A', '52550574687012'),
    ('ナノガラス脱毛パッド２冬テスト（別の動画）', '52591064841012', 'ナノガラス脱毛パッド２ の A', '6982375685008'),
    ('伸縮ガラスクリーナー sabu2（別の動画・12/13 は 22:13 まで）', '52592441998612', '伸縮ガラスクリーナー（主）の A', '52565416390412'),
]
pr('① 同じ商品に足した広告セット ÷ 同じ日の元の広告（出してからの日数ごと）')
pr('   1人呼ぶ値段の比 ＝ 見せる値段の比 ÷ クリック率の比。カッコは足した側のクリック数')
for name, a, rname, ref in PAIRS:
    d0 = dt(days_of[a][0]); pr(f'■ {name}（{days_of[a][0]} から）↔ {rname}')
    for lo, hi, lab in BUCKETS:
        ds = [d for d in days_of[a] if lo <= (dt(d) - d0).days + 1 <= hi and (ref, d) in by and by[(ref, d)]['link_clicks'] > 0]
        if not ds: continue
        x, y = agg(a, ds), agg(ref, ds)
        if x['link_clicks'] < 5: continue
        cpc = (x['cost'] / x['link_clicks']) / (y['cost'] / y['link_clicks'])
        cpm = (x['cost'] / x['imp']) / (y['cost'] / y['imp'])
        ctr = (x['link_clicks'] / x['imp']) / (y['link_clicks'] / y['imp'])
        v3 = (x['video_3s'] / x['imp']) / (y['video_3s'] / y['imp']) if x['video_3s'] and y['video_3s'] else float('nan')
        pr(f"   {lab}: 1人 {x['cost']/x['link_clicks']:.0f} ↔ {y['cost']/y['link_clicks']:.0f}円＝×{cpc:.2f}（見せる値段 ×{cpm:.2f}・クリック率 ×{ctr:.2f}・3秒まで見た ×{v3:.2f}）（{int(x['link_clicks'])}クリック）")
pr('')
# ② 一般: 出してから14日以上の広告
acct_cpc = lambda dates, excl: (lambda t: t)(None)
def ratio_block(min_span, early, late, min_early, min_late, start_from):
    R = []
    for a, ds in days_of.items():
        d0 = dt(ds[0])
        if ds[0] < start_from or (dt(ds[-1]) - d0).days + 1 < min_span: continue
        E = [d for d in ds if early[0] <= (dt(d) - d0).days + 1 <= early[1]]
        Lt = [d for d in ds if late[0] <= (dt(d) - d0).days + 1 <= late[1]]
        xe, xl = agg(a, E), agg(a, Lt)
        if xe['link_clicks'] < min_early or xl['link_clicks'] < min_late: continue
        def acc(dates):
            t = collections.Counter()
            for d in dates: t.update(acct[d])
            for d in dates: t.subtract(by[(a, d)])
            return t
        ae, al = acc(E), acc(Lt)
        rc = ((xe['cost'] / xe['link_clicks']) / (ae['cost'] / ae['link_clicks'])) / ((xl['cost'] / xl['link_clicks']) / (al['cost'] / al['link_clicks']))
        rm = ((xe['cost'] / xe['imp']) / (ae['cost'] / ae['imp'])) / ((xl['cost'] / xl['imp']) / (al['cost'] / al['imp']))
        rt = ((xe['link_clicks'] / xe['imp']) / (ae['link_clicks'] / ae['imp'])) / ((xl['link_clicks'] / xl['imp']) / (al['link_clicks'] / al['imp']))
        R.append((rc, rm, rt))
    return R
for span, early, late, me, ml, lab in [(14, (1, 2), (3, 14), 30, 100, '出してから14日以上続いた広告: 1〜2日目 ÷ 3〜14日目'),
                                        (7, (1, 2), (3, 7), 20, 50, '出してから7日以上続いた広告: 1〜2日目 ÷ 3〜7日目')]:
    R = ratio_block(span, early, late, me, ml, '2026-04-15')
    pr(f'② {lab}（4/15 以降に出した広告・店全体のほかの広告で同じ日にそろえた比・{len(R)}本）')
    for i, nm in enumerate(('1人呼ぶ値段', '見せる値段', 'クリック率')):
        v = [r[i] for r in R]
        pr(f"   {nm}: 真ん中 ×{st.median(v):.2f}（下から1/4 ×{st.quantiles(v, n=4)[0]:.2f}・上から1/4 ×{st.quantiles(v, n=4)[2]:.2f}）・1〜2日目のほうが高い（大きい）本数 {sum(1 for x in v if x > 1)}/{len(v)}")
pr('   注: 早く止めた広告（最初が悪かった広告が多い）は入らない＝続いた広告だけを見ている')
open(D + 'newad_cost_1213.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
