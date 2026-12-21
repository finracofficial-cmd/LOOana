# 12/21 10時台 ユーザー「今日時点のパフォーマンス悪い…広告費も今日あまり使われてないのかな。とにかく今何をしたらいいんですか」
# 0〜9時台どうしで 11/30〜12/20 と今日を並べる（Meta の時間別・Shopify の来訪と注文・日予算の記録）
import csv, collections, math, re, datetime, sys
MH = open('meta_hourly_1130_1221.txt', encoding='utf-8').read().splitlines()
S = {}
for l in MH:
    m = re.match(r'\s*(\d{4}-\d\d-\d\d),"(\d\d):', l)
    if not m: continue
    d, h = m.group(1), int(m.group(2))
    p = l.split('",')[1].split(',')
    c, i, k = float(p[0]), float(p[1]), float(p[2]) if p[2] != 'null' else 0
    if h <= 9:
        a = S.setdefault(d, [0, 0, 0]); a[0] += c; a[1] += i; a[2] += k
SH = {r['day']: r for r in csv.DictReader(open('shop_h09.csv', encoding='utf-8'))}
# 日予算: その日の最後の記録（a,b… は同じ日の後の記録）。当日は 0時台の記録＝朝の値
B = collections.OrderedDict()
cur = {}
for r in csv.DictReader(open('/home/user/LOOana/data/budget-snapshots.csv', encoding='utf-8')):
    d = r['snapshot_date'][:10]
    B.setdefault(r['snapshot_date'], {})[(r['campaign'], r['adset'])] = float(r['daily_budget'] or 0)
bud = {}
state = {}
for k, v in B.items():
    if k[:10] != getattr(sys, '_last', None):
        pass
    state.update(v) if len(k) > 10 else state.update(v)
    if len(k) == 10:  # 日付だけの行はその日の全体の写し
        state = dict(v)
    bud[k[:10]] = sum(state.values())
out = ['12/21 0〜9時台（10:15 の取得）↔ 11/30〜12/20 の同じ時刻（12/14 は Meta の障害の日なので比べから外す）', '']
out.append('日付 曜 | 広告費 | 日予算 | 使った割合 | 表示 | クリック | 1人呼ぶ値段 | 1,000回 | クリック率 | 来訪 | 来訪/1,000円 | カート% | 注文 | 来訪×3% | 注文/来訪')
rows = []
for d in sorted(S):
    if d not in SH: continue
    c, i, k = S[d]; s = SH[d]
    v = int(s['sessions']); ca = int(s['sessions_with_cart_additions']); o = int(s['orders'])
    b = bud.get(d) or bud.get(max(x for x in bud if x <= d))
    wd = '月火水木金土日'[datetime.date.fromisoformat(d).weekday()]
    rows.append((d, wd, c, b, c / b, i, k, c / k, c / i * 1000, k / i, v, v / c * 1000, ca / v, o, v * 0.03, o / v))
    out.append(f"{d[5:]} {wd} | {c:,.0f} | {b:,.0f} | {c/b:.1%} | {i:,.0f} | {k:.0f} | {c/k:.0f}円 | {c/i*1000:,.0f} | {k/i:.2%} | {v} | {v/c*1000:.1f} | {ca/v:.1%} | {o} | {v*0.03:.1f} | {o/v:.2%}")
T = rows[-1]; P = [r for r in rows[:-1] if r[0] != '2026-12-14']
def rank(j):
    vals = [r[j] for r in P]; return sum(1 for x in vals if x < T[j]), len(vals), sorted(vals)[len(vals)//2], min(vals), max(vals)
out += ['', '今日の位置（過去の日で今日より小さい日の数／日数・真ん中・最小〜最大）']
for name, j, f in [('広告費', 2, '{:,.0f}'), ('使った割合', 4, '{:.1%}'), ('1人呼ぶ値段', 7, '{:.0f}円'), ('1,000回見せる値段', 8, '{:,.0f}'), ('クリック率', 9, '{:.2%}'), ('来訪', 10, '{:.0f}'), ('来訪/1,000円', 11, '{:.1f}'), ('カートに入れる割合', 12, '{:.1%}'), ('注文', 13, '{:.0f}'), ('注文/来訪', 15, '{:.2%}')]:
    lo, n, md, mn, mx = rank(j)
    out.append(f"  {name}: 今日 {f.format(T[j])}｜{lo}/{n}｜真ん中 {f.format(md)}｜{f.format(mn)}〜{f.format(mx)}")
# 注文: 来訪からの見込み（過去の 0〜9時台の合計の割合）
pv = sum(r[10] for r in P); po = sum(r[13] for r in P); rate = po / pv
lam = T[10] * rate
cdf = sum(math.exp(-lam) * lam**x / math.factorial(x) for x in range(int(T[13]) + 1))
out.append(f"  注文の見込み（過去の0〜9時台の割合 {rate:.2%} × 来訪 {T[10]}）{lam:.1f}件 → {T[13]}件以下 {cdf:.0%}")
# 平日（月〜金）だけの真ん中
wk = [r for r in P if r[1] in '月火水木金']
out.append(f"  平日だけ（{len(wk)}日）の真ん中: 広告費 {sorted(r[2] for r in wk)[len(wk)//2]:,.0f}・1人 {sorted(r[7] for r in wk)[len(wk)//2]:.0f}円・来訪 {sorted(r[10] for r in wk)[len(wk)//2]:.0f}・注文 {sorted(r[13] for r in wk)[len(wk)//2]:.0f}・注文/来訪 {sorted(r[15] for r in wk)[len(wk)//2]:.2%}")
open('today_h09_1221.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
