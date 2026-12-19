# 12/19 10時 ユーザー「見せる値段高かったら安くするための工夫ある？今からでも変えた方がいい？」
# data/daily/daily_ad_video.csv（4/1〜）から:
#  ①出し始め（1〜2日目）の見せる値段が高かった広告は、そのあと下がったか（同じ日のほかの広告との比・カタログを除く）
#  ②下がり方は「押されている広告」と「押されていない広告」で違うか（1〜2日目のクリック率を同じ日のほかの広告との比で分ける）
# 7日以上続いた広告だけ＝早く止めた広告は入らない（生き残りの偏りあり）
import csv, collections, statistics as st, datetime
ROWS = [r for r in csv.DictReader(open('/home/user/LOOana/data/daily/daily_ad_video.csv', encoding='utf-8'))]
tot = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
ad = collections.defaultdict(dict); name = {}
for r in ROWS:
    c, i, k = float(r['cost'] or 0), float(r['imp'] or 0), float(r['link_clicks'] or 0)
    if i <= 0 or 'カタログ' in r['campaign']: continue
    T = tot[r['date']]; T[0] += c; T[1] += i; T[2] += k
    a = ad[r['ad_id']].setdefault(r['date'], [0.0, 0.0, 0.0]); a[0] += c; a[1] += i; a[2] += k
    name[r['ad_id']] = r['campaign']
def win(aid, idx, ks):
    c = i = k = oc = oi = ok = 0.0
    for kk in ks:
        if kk not in idx: continue
        d = idx[kk]; a = ad[aid][d]; T = tot[d]
        c += a[0]; i += a[1]; k += a[2]; oc += T[0] - a[0]; oi += T[1] - a[1]; ok += T[2] - a[2]
    if i < 300 or oi <= 0: return None
    return (c / i) / (oc / oi), (k / i) / (ok / oi), i
res = []
for aid, dd in ad.items():
    ds = sorted(dd)
    if ds[0] < '2026-04-02': continue
    f = datetime.date.fromisoformat(ds[0])
    idx = {(datetime.date.fromisoformat(d) - f).days + 1: d for d in ds}
    if max(idx) < 7: continue
    e = win(aid, idx, (1, 2)); m = win(aid, idx, (4, 5, 6, 7)); l = win(aid, idx, range(8, 15))
    if not e or not m: continue
    res.append((aid, e, m, l))
out = [f"7日以上続いた広告 {len(res)}本（見せる値段・クリック率は同じ日のほかの広告との比。カタログ全部（テスト）を除く）"]
def show(lab, rs):
    if not rs: return
    a = [m[0] / e[0] for _, e, m, _ in rs]; b = [l[0] / e[0] for _, e, _, l in rs if l]
    out.append(f"  {lab}: {len(rs)}本・1〜2日目の見せる値段 真ん中 ×{st.median([e[0] for _, e, _, _ in rs]):.2f} → 4〜7日目は1〜2日目の ×{st.median(a):.2f}（下がった {sum(x < 0.95 for x in a)}本・同じくらい {sum(0.95 <= x <= 1.05 for x in a)}本・上がった {sum(x > 1.05 for x in a)}本）"
               + (f" → 8〜14日目 ×{st.median(b):.2f}（{len(b)}本）" if b else ''))
out.append('■ ① 1〜2日目の見せる値段の高さで分けた')
show('1〜2日目 ×1.4 以上', [x for x in res if x[1][0] >= 1.4])
show('×1.1〜1.4', [x for x in res if 1.1 <= x[1][0] < 1.4])
show('×1.1 未満', [x for x in res if x[1][0] < 1.1])
out.append('■ ② 1〜2日目のクリック率（同じ日のほかの広告比）で分けた')
show('よく押された（×1.2 以上）', [x for x in res if x[1][1] >= 1.2])
show('ふつう（×0.85〜1.2）', [x for x in res if 0.85 <= x[1][1] < 1.2])
show('押されなかった（×0.85 未満）', [x for x in res if x[1][1] < 0.85])
# 1〜2日目のクリック率 と 4〜7日目までの見せる値段の下がり方 の相関
import math
xs = [math.log(e[1]) for _, e, m, _ in res]; ys = [math.log(m[0] / e[0]) for _, e, m, _ in res]
mx, my = st.mean(xs), st.mean(ys)
r = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
out.append(f"  1〜2日目のクリック率 ↔ 4〜7日目の見せる値段の動き 相関 {r:+.2f}（マイナス＝押される広告ほど見せる値段が下がる）")
# 同じ日の中で: クリック率の高い広告ほど見せる値段が安いか（4〜7日目・広告どうし）
xs2 = [math.log(m[1]) for _, e, m, _ in res]; ys2 = [math.log(m[0]) for _, e, m, _ in res]
mx, my = st.mean(xs2), st.mean(ys2)
r2 = sum((x - mx) * (y - my) for x, y in zip(xs2, ys2)) / math.sqrt(sum((x - mx) ** 2 for x in xs2) * sum((y - my) ** 2 for y in ys2))
out.append(f"  参考: 4〜7日目のクリック率 ↔ 見せる値段（広告どうし）相関 {r2:+.2f}（相手が年配だと両方高くなるので、この相関は相手の違いが混ざる）")
open('/home/user/LOOana/scripts/daily/ic1219/cpmfix/cpmfix_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
