# -*- coding: utf-8 -*-
"""12/12 09:1x（自分で入れた確認）: 12/11 の夜（22時〜12/12 朝8時台）を前の晩と並べる。
入力: night_0912_raw.json（Shopify graphql・09:12 取得: sessions/sales の時間別〔時刻は UTC 表記〕・ordersCount〔gateway:shopify_payments〕・
検索から来た人の日別・広告の印が無い注文の日別・12/11 22時からの注文の一覧）。数字はこのスクリプトに書かない。"""
import json, datetime, math, statistics as st, collections, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
N = json.load(open('night_0912_raw.json', encoding='utf-8'))['data']
for k in ('s', 'h', 'search_day', 'untag_day'): assert not N[k]['parseErrors'], (k, N[k]['parseErrors'])
out = []
def P(s=''): print(s); out.append(s)
def ple(k, l): return 1.0 if l <= 0 else min(1.0, sum(math.exp(-l + i * math.log(l) - math.lgamma(i + 1)) for i in range(int(k) + 1)))
def ble(k, n, p): return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(int(k) + 1))
jst = lambda t: datetime.datetime.strptime(t, '%Y-%m-%dT%H:%M:%SZ') + datetime.timedelta(hours=9)
S = {}; H = {}
for r in N['s']['tableData']['rows']: S[jst(r['hour'])] = [int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_reached_checkout']), int(r['sessions_that_completed_checkout'])]
for r in N['h']['tableData']['rows']: H[jst(r['hour'])] = int(r['orders'])
def night(d, n=11, h0=22):
    b = datetime.datetime.fromisoformat(d) + datetime.timedelta(hours=h0); hs = [b + datetime.timedelta(hours=h) for h in range(n)]
    return [sum(S.get(h, [0] * 4)[i] for h in hs) for i in range(4)] + [sum(H.get(h, 0) for h in hs)]
D = [(datetime.date(2026, 11, 20) + datetime.timedelta(days=i)).isoformat() for i in range(22)]   # 11/20〜12/11 の夜
nv = {d: night(d) for d in D}
base = [nv[d] for d in D if d <= '2026-12-08']            # 12/08 の夜まで（19晩）
T = '2026-12-11'; x = nv[T]
P('■ 夜（22時〜翌朝8時台）: 来訪・カートに入れた（割合）・決済画面・完了・注文')
for d in D[-10:]:
    v = nv[d]; P(f"  {d[5:]}の夜: 来訪 {v[0]}・カート {v[1]}（{v[1]/v[0]:.1%}）・決済画面 {v[2]}・完了 {v[3]}・注文 {v[4]}（来訪あたり {v[4]/v[0]:.2%}）")
bo = sorted(v[4] for v in base); bc = sorted(v[1] / v[0] for v in base); br = sorted(v[4] / v[0] for v in base)
P(f"  11/20〜12/08 の19晩: 注文 {bo[0]}〜{bo[-1]}件（中央値 {st.median(bo):.0f}）・カートに入れる割合 {bc[0]:.1%}〜{bc[-1]:.1%}（中央値 {st.median(bc):.1%}）・来訪あたり注文 {br[0]:.2%}〜{br[-1]:.2%}（中央値 {st.median(br):.2%}）")
pr = sum(v[4] for v in base) / sum(v[0] for v in base); pc = sum(v[1] for v in base) / sum(v[0] for v in base)
ex = x[0] * pr; exc = x[0] * pc
sdo = st.pstdev([v[4] for v in base]); sdc = st.pstdev([v[1] / v[0] for v in base])
P(f"  12/11 の夜: 注文 {x[4]}件 ↔ 来訪 {x[0]} から19晩の買われ方で見込む {ex:.1f}件（この数以下 {ple(x[4], ex):.0%}）・19晩で今夜より少ない晩 {sum(v[4] < x[4] for v in base)}/19｜カート {x[1]} ↔ 見込み {exc:.1f}（この数以下 {ble(x[1], x[0], pc):.0%}）・割合は19晩の {(x[1]/x[0]-st.mean(v[1]/v[0] for v in base))/sdc:+.1f}σ")
P(f"  来訪×3% ＝ {x[0]*0.03:.1f}件")
P('')
P('■ 夜の注文のうちカード（Shopify Payments）: ' + '・'.join(f"{k[:2]}/{k[2:]}の夜 {N['c'+k]['count']}/{N['t'+k]['count']}" for k in ('1205', '1206', '1207', '1208', '1209', '1210', '1211')))
for k in ('1205', '1206', '1207', '1208', '1209', '1210', '1211'):
    d = f"2026-12-{k[2:]}"; assert N['t' + k]['count'] == nv[d][4], (k, N['t' + k]['count'], nv[d][4])
P('  （ordersCount と時間別の orders は7晩とも一致）')
od = [o for o in N['od']['nodes'] if jst(o['createdAt']) < datetime.datetime(2026, 12, 12, 9)]
gaps = [(jst(od[i + 1]['createdAt']) - jst(od[i]['createdAt'])).total_seconds() / 60 for i in range(len(od) - 1)]
P(f"  12/11 22:00〜12/12 08:59 の注文 {len(od)}件: " + '・'.join(f"{jst(o['createdAt']).strftime('%H:%M')}{'' if 'shopify_payments' in o['paymentGatewayNames'] else '（' + ('スマホ決済' if any('スマホ' in g for g in o['paymentGatewayNames']) else 'Paidy' if any('aidy' in g for g in o['paymentGatewayNames']) else '/'.join(o['paymentGatewayNames'])) + '）'}" for o in od))
if gaps: P(f"  注文の間がいちばん空いたのは {max(gaps):.0f}分")
P('')
P('■ 時間帯ごと（12/11 の夜 ↔ 19晩の合計の割合）')
for lab, h0, n in (('22〜23時台', 22, 2), ('0〜5時台', 24, 6), ('6〜8時台', 30, 3)):
    v = night(T, n, h0); bs = [night(d, n, h0) for d in D if d <= '2026-12-08']; p = sum(b[4] for b in bs) / sum(b[0] for b in bs); c = sum(b[1] for b in bs) / sum(b[0] for b in bs)
    P(f"  {lab}: 来訪 {v[0]}・カート {v[1]}（{v[1]/max(v[0],1):.1%}｜19晩 {c:.1%}）・注文 {v[4]}（見込み {v[0]*p:.1f}・この数以下 {ple(v[4], v[0]*p):.0%}）")
P('')
P('■ 検索から来た人（日ごと: 来訪・カート・決済画面・購入）')
sd = {r['day'][:10]: [int(r[k]) for k in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')] for r in N['search_day']['tableData']['rows']}
bs = [sd[d] for d in sorted(sd) if d <= '2026-12-09']; bt = [sum(v[i] for v in bs) for i in range(4)]
P(f"  11/27〜12/09（{len(bs)}日）: 来訪 {bt[0]}・カート {bt[1]}・購入 {bt[3]}（来訪あたり {bt[3]/bt[0]:.2%}）")
for d in sorted(sd)[-5:]: P(f"  {d[5:]}: 来訪 {sd[d][0]}・カート {sd[d][1]}・決済画面 {sd[d][2]}・購入 {sd[d][3]}")
r3 = [sd.get(d, [0] * 4) for d in ('2026-12-10', '2026-12-11', '2026-12-12')]; s3 = sum(v[0] for v in r3); p3 = sum(v[3] for v in r3); e3 = s3 * bt[3] / bt[0]
P(f"  12/10〜12/12 09時: 来訪 {s3}・購入 {p3} ↔ 見込み {e3:.1f}件（この数以下 {ple(p3, e3):.1%}）")
P('')
P('■ 広告の印（utm_medium）が無い注文（日ごと・参照元別）')
un = collections.defaultdict(collections.Counter)
for r in N['untag_day']['tableData']['rows']: un[r['day'][:10]][r['order_referrer_source'] or '参照元なし'] += int(r['orders'])
days = [(datetime.date(2026, 11, 27) + datetime.timedelta(days=i)).isoformat() for i in range(16)]
b = [sum(un[d].values()) for d in days if d <= '2026-12-07']
P(f"  11/27〜12/07: 1日 {sum(b)/len(b):.1f}件（{min(b)}〜{max(b)}）")
for d in days[-5:]: P(f"  {d[5:]}: {sum(un[d].values())}件（" + '・'.join(f"{k} {v}" for k, v in un[d].most_common()) + '）')
open('night_1212.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
