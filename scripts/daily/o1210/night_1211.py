# -*- coding: utf-8 -*-
"""12/11 定例: 前の晩（12/10 22:00〜12/11 01:49）の注文・カードの注文・来訪の段ごとを、同じ時刻で切った前の8晩と並べる（12/10 に決めた毎朝の確認）。
入力: night_card_0149_raw.json（ordersCount・gateway:shopify_payments・12/10 22時からの注文の一覧）・sess_hourly_1202_1211_0150_raw.json（来訪の段・時刻は UTC 表記）・
      abandoned_night_0150_raw.json・abandoned_daily_1127_1207_raw.json（連絡先まで入れて止めた決済の数）。01時台は 01:49 までの途中。"""
import json, math, datetime, os
D0 = os.path.dirname(os.path.abspath(__file__)) + '/'
out = []
def P(s=''): print(s); out.append(s)
ple = lambda k, l: sum(math.exp(-l + i * math.log(l) - math.lgamma(i + 1)) for i in range(k + 1)) if l > 0 else 1.0
C = json.load(open(D0 + 'night_card_0149_raw.json'))['data']
N = ['1202', '1203', '1204', '1205', '1206', '1207', '1208', '1209', '1210']
S = {}
for r in json.load(open(D0 + 'sess_hourly_1202_1211_0150_raw.json'))['data']['s']['tableData']['rows']:
    t = datetime.datetime.strptime(r['hour'], '%Y-%m-%dT%H:%M:%SZ') + datetime.timedelta(hours=9)
    S[t] = [int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_reached_checkout']), int(r['sessions_that_completed_checkout'])]
def night(k):   # その晩の 22・23・0・1時台
    d = datetime.datetime(2026, int(k[:2]), int(k[2:]), 22); return [sum(S[d + datetime.timedelta(hours=h)][i] for h in range(4)) for i in range(4)]
P('■ 前の晩の確認（22:00〜翌 01:49・同じ時刻で切った9晩。注文＝Shopify の注文数・カード＝Shopify Payments・来訪の段は 22〜01時台〔今夜の 01時台は 01:49 まで〕）')
rows = []
for k in N:
    t, c = C['t' + k]['count'], C['c' + k]['count']; s = night(k); rows.append((k, t, c, s))
    P(f"  {k[:2]}/{k[2:]} の晩: 注文 {t}・うちカード {c}｜来訪 {s[0]}・カート {s[1]}（{s[1]/s[0]:.1%}）・決済画面 {s[2]}・完了 {s[3]}")
pv = rows[:-2]; kn, tn, cn, sn = rows[-1]; ky, ty, cy, sy = rows[-2]   # 前の7晩（12/02〜12/08）を「ふだん」とする（12/09 の晩はカードの注文が止まった晩）
ps = sum(r[3][0] for r in pv); pc = sum(r[3][1] for r in pv); pk = sum(r[3][2] for r in pv); pd = sum(r[3][3] for r in pv); po = sum(r[1] for r in pv); pcard = sum(r[2] for r in pv)
P(f"  ふだん（12/02〜12/08 の7晩）: 注文 {po/7:.1f}/晩（{min(r[1] for r in pv)}〜{max(r[1] for r in pv)}）・カード {pcard/7:.1f}/晩（{min(r[2] for r in pv)}〜{max(r[2] for r in pv)}）・来訪 {ps/7:.0f}/晩・カートに入れる割合 {pc/ps:.2%}・完了÷来訪 {pd/ps:.2%}・完了÷決済画面 {pd/pk:.0%}")
for lab, t, c, s in (('12/09 の晩', ty, cy, sy), ('12/10 の晩（今夜）', tn, cn, sn)):
    e_o = s[0] * po / ps; e_c = s[0] * pc / ps
    P(f"  {lab}: 来訪 {s[0]} から見込む注文 {e_o:.1f}件 → {t}件（この数以下 {ple(t, e_o):.2%}）・見込むカート {e_c:.1f} → {s[1]}（この数以下 {ple(s[1], e_c):.2%}）・決済画面 {s[2]} → 完了 {s[3]}")
od = C['od']['nodes']
P('  12/10 22:00 からの注文: ' + '・'.join(f"{o['name']} {(datetime.datetime.strptime(o['createdAt'], '%Y-%m-%dT%H:%M:%SZ') + datetime.timedelta(hours=9)).strftime('%H:%M')} {'カード' if 'shopify_payments' in o['paymentGatewayNames'] else 'スマホ決済など'}" for o in od) + f"（{len(od)}件・01:49 の取得）")
# 12/10 の夕方からの時間ごと
P('  12/10 17時台〜12/11 01時台（来訪・カート・決済画面・完了）: ' + '・'.join(f"{t.strftime('%H')}時台 {S[t][0]}/{S[t][1]}/{S[t][2]}/{S[t][3]}" for t in sorted(S) if datetime.datetime(2026, 12, 10, 17) <= t <= datetime.datetime(2026, 12, 11, 1)))
NL = json.load(open(D0 + 'night_lp_src_2223_raw.json'))['data']
def tb(k): return NL[k]['tableData']['rows']
t1 = tb('night_src_1210'); t7 = tb('night_src_1203_1209')
for src_ in ('social', 'direct'):
    a1 = [r for r in t1 if r['referrer_source'] == src_][0]; a7 = [r for r in t7 if r['referrer_source'] == src_][0]
    e = int(a1['sessions']) * int(a7['sessions_with_cart_additions']) / int(a7['sessions'])
    P(f"  12/10 の 22〜23時台・{src_}: 来訪 {a1['sessions']}・カート {a1['sessions_with_cart_additions']}（12/03〜12/09 の同じ時間は {a7['sessions_with_cart_additions']}/{a7['sessions']}＝{int(a7['sessions_with_cart_additions'])/int(a7['sessions']):.1%} → 見込み {e:.1f}・この数以下 {ple(int(a1['sessions_with_cart_additions']), e):.1%}）・完了 {a1['sessions_that_completed_checkout']}")
P('  12/10 の 22〜23時台・着いた商品ページ別（来訪/カート/完了）: ' + '・'.join(f"{r['landing_page_path'].replace('/products/', '')[:28]} {r['sessions']}/{r['sessions_with_cart_additions']}/{r['sessions_that_completed_checkout']}" for r in tb('night_lp_1210')[:10]) + '＝1つの商品ではなく全体で低い')
A = json.load(open(D0 + 'abandoned_night_0150_raw.json'))['data']; B = json.load(open(D0 + 'abandoned_daily_1127_1207_raw.json'))['data']
P('  連絡先まで入れて止めた決済（1日）: ' + '・'.join(f"{k[1:3]}/{k[3:]} {v['count']}" for k, v in sorted(B.items())) + '・' + '・'.join(f"{k[1:3]}/{k[3:]} {A[k]['count']}" for k in ('d1208', 'd1209', 'd1210')) + '｜22:00〜01:50 だけ: ' + '・'.join(f"{k[1:3]}/{k[3:]} {A[k]['count']}" for k in sorted(A) if k[0] == 'a'))
P('  ページ（01:51・確認用ブラウザ・iPhone 13・計測の通信は止めた・page_check_0155.txt）: 伸縮ガラスクリーナー・ナノガラス脱毛パッド・W固定スマホ車載ホルダー・4-in-1マルチクリーナー・スマートノーズEMS美顔器・壁掛けディスペンサーはカートに入った。')
P('    2WAY防眩サンバイザーは1回目は入らず、やり直しの3回は入った（1回目の /cart/add.js が 429〔接続の確認の画面〕→ 再送で 200・page_check_visor_0200.txt）。')
P('    その後こちらのブラウザはページ自体が 429（Just a moment...）になった（01:54・page_diag_0156.txt）＝短い間に十数回開いたこちらの通信が止められた形で、お客さんにも出ているかは分からない（未確認）。これ以上は試していない。')
open(D0 + 'night_1211.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
