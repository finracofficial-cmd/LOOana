# -*- coding: utf-8 -*-
"""12/12 19時台 ユーザー「偶然でも悪い方引き続けるとかってなくない？もっと偶然以外で論理的に説明して」。
日ごとの「広告から来た注文 ÷ Meta のクリック」が、前後14日の水準からどれだけ外れたかを、
偶然だけの幅と比べ、偶然以外の候補（曜日・楽天/Amazon のセール・5と0の日・給料日・予算を動かした日・
クリックの安さ・広告費の使いすぎ・出したての広告）で分けて確かめる。
入力: shop_daily_0629_1211_raw.json（Shopify 日ごと）・data/daily/daily_ad_video.csv（Meta 広告ごと日ごと）・
      data/budget-snapshots.csv・events_1212.json（セールの日程。外の資料・一部は予想）
"""
import json, csv, collections, math, datetime, statistics as st
R = '/home/user/LOOana/'
d = json.load(open('shop_daily_0629_1211_raw.json'))['data']
rows = lambda k: d[k]['tableData']['rows']
S = {r['day']: r for r in rows('a')}
O = {r['day']: int(r['orders']) for r in rows('b')}
PAID = collections.Counter(); OTH = collections.Counter()
for r in rows('c'):
    (PAID if r['order_utm_medium'] == 'paid' else OTH)[r['day']] += int(r['orders'])
RET = {r['day']: int(r['orders']) for r in rows('d') if r['new_or_returning_customer'] == 'Returning'}
M = collections.defaultdict(lambda: [0.0, 0, 0])
first = {}
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    m = M[r['date']]; m[0] += float(r['cost']); m[1] += int(r['imp']); m[2] += int(r['link_clicks'])
    first.setdefault(r['campaign'], r['date']); first[r['campaign']] = min(first[r['campaign']], r['date'])
NEW = collections.Counter()
for r in csv.DictReader(open(R + 'data/daily/daily_ad_video.csv', encoding='utf-8')):
    age = (datetime.date.fromisoformat(r['date']) - datetime.date.fromisoformat(first[r['campaign']])).days
    if age <= 3: NEW[r['date']] += float(r['cost'])
# 予算（その日の最後のスナップショット）
snap = collections.defaultdict(dict)
for r in csv.DictReader(open(R + 'data/budget-snapshots.csv', encoding='utf-8')):
    snap[r['snapshot_date'][:10]][(r['campaign'], r['adset'])] = float(r['daily_budget'] or 0)   # 同じ日の後のものが上書き
days = sorted(d0 for d0 in O if d0 in M and d0 in S)
ev = json.load(open('events_1212.json'))
def in_ev(day, key):
    for a, b in ev[key]:
        if a <= day <= b: return True
    return False
def last_days(day, key, n=2):
    for a, b in ev[key]:
        e = datetime.date.fromisoformat(b)
        if 0 <= (e - datetime.date.fromisoformat(day)).days < n: return True
    return False

out = []
pr = lambda s: out.append(s)
ratio = {x: PAID[x] / M[x][2] for x in days}
cpc = {x: M[x][0] / M[x][2] for x in days}
res = {}
for i, x in enumerate(days):
    win = [ratio[y] for y in days[max(0, i - 7):i] + days[i + 1:i + 8]]
    base = st.median(win)
    e = M[x][2] * base
    cw = st.median([cpc[y] for y in days[max(0, i - 7):i] + days[i + 1:i + 8]])
    res[x] = dict(z=(PAID[x] - e) / math.sqrt(e), lr=math.log(PAID[x] / e), e=e, o=PAID[x], rcpc=cpc[x] / cw)
xs = days
z = [res[x]['z'] for x in xs]
pr(f'期間 {xs[0]}〜{xs[-1]}（{len(xs)}日）。物差し＝広告から来た注文（utm=paid）÷ Meta のクリック。各日の見込み＝その日のクリック × 前後7日ずつの中央値')
pr(f'ばらつき（偶然だけなら 1.00）: {st.mean([v*v for v in z]):.2f}')
def corr(a, b):
    ma, mb = st.mean(a), st.mean(b)
    return sum((p - ma) * (q - mb) for p, q in zip(a, b)) / math.sqrt(sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b))
pr(f'前の日との続き方（相関）: 1日後 {corr(z[:-1], z[1:]):+.2f}・2日後 {corr(z[:-2], z[2:]):+.2f}・3日後 {corr(z[:-3], z[3:]):+.2f}')
# 連続の長さ
runs = []; cur = 0
for v in z:
    if v < -1: cur += 1
    else:
        if cur: runs.append(cur)
        cur = 0
if cur: runs.append(cur)
pr(f'見込みより 1σ 以上悪い日の連続: {collections.Counter(runs)}（偶然だけなら 1σ 以上悪い日は 16% ずつ）')
pr('')
def grp(name, flag):
    a = [res[x]['lr'] for x in xs if flag(x)]; b = [res[x]['lr'] for x in xs if not flag(x)]
    oa = sum(res[x]['o'] for x in xs if flag(x)); ea = sum(res[x]['e'] for x in xs if flag(x))
    if len(a) < 3: return
    se = math.sqrt(st.pvariance(a) / len(a) + st.pvariance(b) / len(b))
    diff = st.mean(a) - st.mean(b)
    pr(f'{name:<34} 該当 {len(a):>3}日: 注文 実際 {oa:>6} ÷ 見込み {ea:>8.1f} = ×{oa/ea:.3f}｜ほかの日との差 {math.exp(diff):.3f}倍（{diff/se:+.1f}σ）')
dow = lambda x: datetime.date.fromisoformat(x).weekday()
for k, n in enumerate('月火水木金土日'):
    grp(f'曜日 {n}', lambda x, k=k: dow(x) == k)
pr('')
grp('楽天 5と0のつく日', lambda x: int(x[-2:]) % 5 == 0)
grp('楽天 5と0のつく日の前日', lambda x: (int(x[-2:]) + 1) % 5 == 0)
grp('楽天スーパーSALE の期間', lambda x: in_ev(x, 'rakuten_ss'))
grp('楽天スーパーSALE の最後の2日', lambda x: last_days(x, 'rakuten_ss'))
grp('楽天 お買い物マラソン（分かった回）', lambda x: in_ev(x, 'rakuten_marathon'))
grp('楽天 お買い物マラソンの最後の2日', lambda x: last_days(x, 'rakuten_marathon'))
grp('楽天の大きな催し（SALE＋マラソン）', lambda x: in_ev(x, 'rakuten_ss') or in_ev(x, 'rakuten_marathon'))
grp('Amazon の大きなセール', lambda x: in_ev(x, 'amazon'))
grp('給料日の後（25〜27日）', lambda x: 25 <= int(x[-2:]) <= 27)
grp('月初（1〜3日）', lambda x: int(x[-2:]) <= 3)
grp('月末（28日〜）', lambda x: int(x[-2:]) >= 28)
pr('')
# 予算を動かした日
chg = {}
sd = sorted(snap)
for i, x in enumerate(sd[1:], 1):
    p, c = snap[sd[i - 1]], snap[x]
    common = [k for k in c if k in p and p[k] > 0 and c[k] > 0]
    tot = sum(p[k] for k in common)
    up = sum(max(0, c[k] - p[k]) for k in common); dn = sum(max(0, p[k] - c[k]) for k in common)
    chg[x] = (up / tot if tot else 0, dn / tot if tot else 0)
has = lambda x: x in chg
grp('予算を上げた日（合計の5%以上）', lambda x: has(x) and chg[x][0] >= 0.05)
grp('予算を下げた日（合計の5%以上）', lambda x: has(x) and chg[x][1] >= 0.05)
grp('予算を大きく動かした日（上げ下げ計10%以上）', lambda x: has(x) and chg[x][0] + chg[x][1] >= 0.10)
grp('予算を動かした翌日（計10%以上）', lambda x: has((datetime.date.fromisoformat(x) - datetime.timedelta(days=1)).isoformat()) and sum(chg[(datetime.date.fromisoformat(x) - datetime.timedelta(days=1)).isoformat()]) >= 0.10)
pr('')
grp('クリックが安い日（前後の0.9倍以下）', lambda x: res[x]['rcpc'] <= 0.9)
grp('クリックが高い日（前後の1.1倍以上）', lambda x: res[x]['rcpc'] >= 1.1)
lr = [res[x]['lr'] for x in xs]; rc = [math.log(res[x]['rcpc']) for x in xs]
pr(f'クリックの値段（前後との比）と買う割合のずれの相関: {corr(rc, lr):+.2f}（クリックが安い日ほど買う割合が低いなら＋）')
grp('出したて（3日以内）の広告に広告費の15%以上', lambda x: NEW[x] / M[x][0] >= 0.15)
pr('')
# 印なしの注文とリピート
oth = {x: OTH[x] for x in xs}
pr(f'印なしの注文（参考）: 1日 平均 {st.mean(oth.values()):.1f}件・広告の注文のずれとの相関 {corr([res[x]["z"] for x in xs], [oth[x] for x in xs]):+.2f}')
pr('')
pr('直近の日（ずれ・クリックの値段の比・予算の動き）:')
for x in xs[-14:]:
    c = chg.get(x, (0, 0))
    pr(f'  {x}（{"月火水木金土日"[dow(x)]}）注文 {res[x]["o"]:>3}／見込み {res[x]["e"]:6.1f}（×{res[x]["o"]/res[x]["e"]:.2f}・{res[x]["z"]:+.1f}σ）'
       f'｜クリックの値段 ×{res[x]["rcpc"]:.2f}｜予算 上げ {c[0]:.0%}・下げ {c[1]:.0%}'
       f'｜{"5と0 " if int(x[-2:])%5==0 else ""}{"楽天SALE " if in_ev(x,"rakuten_ss") else ""}{"Amazon " if in_ev(x,"amazon") else ""}')
open('swing_why_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))

# ---- 追加: クリックの値段との関係を分ける ----
out2 = []
p2 = lambda s: out2.append(s)
def win(i, f):
    return st.median([f(y) for y in days[max(0, i - 7):i] + days[i + 1:i + 8]])
ext = {}
for i, x in enumerate(days):
    cost, imp, clk = M[x]
    ext[x] = dict(
        rcpm=(cost / imp) / win(i, lambda y: M[y][0] / M[y][1]),
        rctr=(clk / imp) / win(i, lambda y: M[y][2] / M[y][1]),
        ryen=(PAID[x] / cost) / win(i, lambda y: PAID[y] / M[y][0]),
        rspc=(int(S[x]['sessions']) / clk) / win(i, lambda y: int(S[y]['sessions']) / M[y][2]),
        rcart=(int(S[x]['sessions_with_cart_additions']) / int(S[x]['sessions'])) / win(i, lambda y: int(S[y]['sessions_with_cart_additions']) / int(S[y]['sessions'])),
        rcomp=(int(S[x]['sessions_that_completed_checkout']) / max(1, int(S[x]['sessions_that_reached_checkout']))) / win(i, lambda y: int(S[y]['sessions_that_completed_checkout']) / max(1, int(S[y]['sessions_that_reached_checkout']))))
L = lambda k: [math.log(ext[x][k]) for x in xs]
p2('■ クリックの値段と買う割合の関係の中身')
p2(f'  買う割合のずれ ↔ クリックの値段 {corr(rc, lr):+.2f}・↔ 見せる値段 {corr(L("rcpm"), lr):+.2f}・↔ 押す割合 {corr(L("rctr"), lr):+.2f}')
p2(f'  広告費1円あたりの注文のずれ ↔ クリックの値段 {corr(rc, L("ryen")):+.2f}（0 に近ければ「1件売る値段」はクリックの値段と関係なく安定）')
p2(f'  来訪 ÷ クリック ↔ クリックの値段 {corr(rc, L("rspc")):+.2f}・カートに入れる割合 ↔ クリックの値段 {corr(rc, L("rcart")):+.2f}・決済の完了 ↔ クリックの値段 {corr(rc, L("rcomp")):+.2f}')
# 回帰: lr = a + b * log(rcpc)
mx, my = st.mean(rc), st.mean(lr)
b = sum((p - mx) * (q - my) for p, q in zip(rc, lr)) / sum((p - mx) ** 2 for p in rc)
adj = {x: res[x]['lr'] - b * math.log(res[x]['rcpc']) for x in xs}
zadj = [adj[x] * math.sqrt(res[x]['e']) for x in xs]
p2(f'  傾き {b:.2f}（クリックが1割安い日は、来た人の買う割合が約{(1-0.9**b)*100:.0f}%低い）')
p2(f'  クリックの値段の分を除いたばらつき: {st.mean([v*v for v in zadj]):.2f}（除く前 {st.mean([v*v for v in z]):.2f}・偶然だけなら 1.00）')
p2(f'  除いたあとの続き方: 1日後 {corr(zadj[:-1], zadj[1:]):+.2f}')
p2('')
p2('■ 悪い日が続いたところ（見込みより 1σ 以上悪い日が3日以上）')
run = []
for x in xs + ['END']:
    if x != 'END' and res[x]['z'] < -1: run.append(x); continue
    if len(run) >= 3:
        p2('  ' + '・'.join(f"{y[5:]}（×{res[y]['o']/res[y]['e']:.2f}・クリック ×{res[y]['rcpc']:.2f}）" for y in run))
    run = []
p2('')
p2('■ 直近の日（来訪÷クリック・カートに入れる割合・決済の完了 を前後の水準との比で）')
for x in xs[-10:]:
    e = ext[x]
    p2(f"  {x[5:]} 注文 ×{res[x]['o']/res[x]['e']:.2f}｜クリックの値段 ×{res[x]['rcpc']:.2f}（見せる値段 ×{e['rcpm']:.2f}・押す割合 ×{e['rctr']:.2f}）"
       f"｜来訪÷クリック ×{e['rspc']:.2f}｜カート ×{e['rcart']:.2f}｜決済の完了 ×{e['rcomp']:.2f}｜クリックの値段の分を除くと ×{math.exp(adj[x]):.2f}")
open('swing_why_1212.txt', 'a', encoding='utf-8').write('\n' + '\n'.join(out2) + '\n')
print('\n'.join(out2))
