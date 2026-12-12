# -*- coding: utf-8 -*-
"""12/12 15時台 ユーザー「なんで昨日めっちゃ悪くて今日めっちゃいいんだよ笑」。新しい取得なし。
入力: scripts/daily/o1211/sess_daily_1004_1211.json（来訪・カート・決済・購入の日ごと）・data/daily/daily_order_bands.csv（注文）・data/daily/daily_ad.csv（広告費）
・scripts/daily/ic1212/h13/*（今日 0〜13時台・時間別）。数字はこのスクリプトに書かない。"""
import json, csv, collections, datetime, statistics as st, math, os
os.chdir('/home/user/LOOana'); out = []
def P(s=''): print(s); out.append(s)
rows = json.load(open('scripts/daily/o1211/sess_daily_1004_1211.json'))['rows']
SE = {r[0][:10]: [int(x) for x in r[1:5]] for r in rows}
OR = {r['date']: int(r['orders']) for r in csv.DictReader(open('data/daily/daily_order_bands.csv'))}
AD = collections.Counter()
for r in csv.DictReader(open('data/daily/daily_ad.csv', encoding='utf-8')): AD[r['date']] += float(r['cost'])
days = sorted(d for d in SE if d in OR and '2026-10-04' <= d <= '2026-12-11')
HOL = {'2026-10-12', '2026-11-03', '2026-11-23'}
wd = lambda d: datetime.date.fromisoformat(d).weekday()
NM = '月火水木金土日'
P(f'■ 曜日ごと（{days[0][5:]}〜{days[-1][5:]}・祝日 {len([d for d in days if d in HOL])}日を除く）: 来訪あたり購入・カートに入れる・1日の注文')
for w in range(7):
    ds = [d for d in days if wd(d) == w and d not in HOL]
    s = sum(SE[d][0] for d in ds); c = sum(SE[d][1] for d in ds); o = sum(OR[d] for d in ds)
    rs = [OR[d] / SE[d][0] for d in ds]
    P(f"  {NM[w]}: {len(ds)}日・購入 {o/s:.2%}（日ごと {min(rs):.2%}〜{max(rs):.2%}）・カート {c/s:.2%}・注文 {o/len(ds):.1f}件/日")
# 金曜 → 土曜の組（同じ週）で、来訪あたり購入がどう動いたか
pairs = []
for d in days:
    if wd(d) == 4:
        n = (datetime.date.fromisoformat(d) + datetime.timedelta(days=1)).isoformat()
        if n in SE and n in OR and d not in HOL and n not in HOL: pairs.append((d, OR[d] / SE[d][0], OR[n] / SE[n][0], OR[d], OR[n]))
P('■ 金曜 → 次の土曜（来訪あたり購入・注文）: ' + '・'.join(f"{d[5:]} {a:.2%}→{b:.2%}（{x}→{y}件）" for d, a, b, x, y in pairs))
P(f"  土曜 ÷ 金曜（来訪あたり購入）: 中央値 ×{st.median(b / a for _, a, b, _, _ in pairs):.2f}・上がった週 {sum(1 for _, a, b, _, _ in pairs if b > a)}/{len(pairs)}")
# 日ごとの来訪あたり購入の、前の日からの動き（どのくらい跳ねるのがふつうか）
r = [OR[d] / SE[d][0] for d in days]; ch = [b / a for a, b in zip(r, r[1:])]
P(f"■ 来訪あたり購入の「前の日比」（{len(ch)}組）: 中央値 ×{st.median(ch):.2f}・10〜90%点 ×{sorted(ch)[len(ch)//10]:.2f}〜×{sorted(ch)[len(ch)*9//10]:.2f}・最大 ×{max(ch):.2f}・最小 ×{min(ch):.2f}")
low = sorted(zip(r, days))[:5]; P('  低かった5日: ' + '・'.join(f"{d[5:]}（{NM[wd(d)]}）{x:.2%}" for x, d in low))
nxt = []
for x, d in low:
    n = (datetime.date.fromisoformat(d) + datetime.timedelta(days=1)).isoformat()
    if n in SE and n in OR: nxt.append(f"{d[5:]} {x:.2%} → {n[5:]} {OR[n]/SE[n][0]:.2%}")
P('  その次の日: ' + '・'.join(nxt))
m = st.mean(r); sd = st.pstdev(r); n_ = st.mean(SE[d][0] for d in days); bn = math.sqrt(m * (1 - m) / n_)
P(f"  日ごとの来訪あたり購入: 平均 {m:.2%}・標準偏差 {sd:.2%}（数の少なさだけで出る幅 {bn:.2%}・比 {sd/bn:.2f}）｜12/11 は {r[-1]:.2%}（{(r[-1]-m)/sd:+.1f}σ）")
open('scripts/daily/ic1212/swing/swing_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
