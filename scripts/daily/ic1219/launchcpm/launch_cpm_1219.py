# 12/19 09時台 ユーザー「だし始めはcpmたかいのかな？？それはどれだけ続く？」
# data/daily/daily_ad_video.csv（4/1〜・広告ごと日ごと）から、出してからの日数ごとの見せる値段を、
# 同じ日のほかの広告（カタログ全部（テスト）を除く）の見せる値段との比で並べる。
# その広告自身の 8〜14日目の比を 1 にそろえる（商品・相手で水準が違う分を消すため）。続いた広告だけ＝生き残りの偏りあり
import csv, collections, statistics as st, sys
ROWS = [r for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv', encoding='utf-8'))]
day_tot = collections.defaultdict(lambda: [0.0, 0.0])
ad = collections.defaultdict(dict); name = {}
for r in ROWS:
    c, i = float(r['cost'] or 0), float(r['imp'] or 0)
    if i <= 0: continue
    if 'カタログ' in r['campaign']: continue
    day_tot[r['date']][0] += c; day_tot[r['date']][1] += i
    a = ad[r['ad_id']].setdefault(r['date'], [0.0, 0.0]); a[0] += c; a[1] += i
    name[r['ad_id']] = (r['campaign'], r['adset'], r['ad'])
def rel(aid, d):
    c, i = ad[aid][d]; T = day_tot[d]
    oc, oi = T[0] - c, T[1] - i
    if oi <= 0 or i < 100: return None
    return (c / i) / (oc / oi)
out = []
for need in (14, 7):
    curves = collections.defaultdict(list); n = 0
    for aid, dd in ad.items():
        ds = sorted(dd)
        first = ds[0]
        if first < '2026-04-02': continue  # 4/1 から出ていた広告は出した日が分からない
        import datetime
        f = datetime.date.fromisoformat(first)
        idx = {(datetime.date.fromisoformat(d) - f).days + 1: d for d in ds}
        if max(idx) < need or sum(1 for k in idx if k <= need) < need - 1: continue
        if need == 14:
            base = [rel(aid, idx[k]) for k in range(8, 15) if k in idx]
        else:
            base = [rel(aid, idx[k]) for k in range(5, 8) if k in idx]
        base = [b for b in base if b]
        if len(base) < 2: continue
        b = st.median(base); n += 1
        for k in range(1, need + 1):
            if k in idx:
                v = rel(aid, idx[k])
                if v: curves[k].append(v / b)
    lab = '8〜14日目' if need == 14 else '5〜7日目'
    out.append(f"■ {need}日以上続いた広告 {n}本（その広告の {lab} を 1 とした、同じ日のほかの広告に対する見せる値段の比・真ん中と上がった本数）")
    for k in range(1, need + 1):
        v = curves[k]
        if not v: continue
        out.append(f"  {k}日目: ×{st.median(v):.2f}（{len(v)}本・1を超えた {sum(1 for x in v if x > 1)}本）")
open('/home/user/LOOana/scripts/daily/ic1219/launchcpm/launch_cpm_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
