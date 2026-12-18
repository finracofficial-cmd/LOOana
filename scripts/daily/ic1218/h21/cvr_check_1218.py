# -*- coding: utf-8 -*-
"""12/18 21時台 ユーザー「サイト全体の cvr をあげるためのチェックをしてほしい」
データの側: ①週ごとの段（来訪→カート→決済画面→購入）10週 ②着いたページごと（12/04〜12/17）③端末×入口ごと（同じ14日）。
ページの側は site_audit_1218.js（audit_low_1218.txt・audit_high_1218.txt・mid_nano_1218.txt）。"""
import json
S = json.load(open('shop_h21_raw.json')); S = S.get('data', S)
R = lambda k: S[k]['tableData']['rows']
I = lambda x: int(float(x or 0))
out = []; P = out.append
P('■ 週ごとの段（来た100人あたり）: 週｜来訪｜カート｜決済画面｜購入｜決済画面→購入｜すぐ帰った｜平均の滞在')
for r in R('wk'):
    s, c, k, d = I(r['sessions']), I(r['sessions_with_cart_additions']), I(r['sessions_that_reached_checkout']), I(r['sessions_that_completed_checkout'])
    P(f"  {r['week']}｜{s:,}｜{c/s*100:.2f}｜{k/s*100:.2f}｜{d/s*100:.2f}｜{d/k:.0%}｜{float(r['bounce_rate']):.0%}｜{float(r['average_session_duration']):.0f}秒")
NM = {'washable-reusable-fuzz-remover': 'ナノガラス脱毛パッド', 'nano-fine-fiber-defogging-and-windproof-window-cleaning-brush': '伸縮ガラスクリーナー',
      'vacuum-adsorption-car-mobile-phone-folding-360-rotating-suction-cup-bracket': 'W固定スマホ車載ホルダー', 'portable-small-wireless-mini-dust-blower': '4-in-1マルチクリーナー',
      'high-end-nose-massager-white': 'スマートノーズEMS美顔器', 'car-day-and-night-sun-goggles': '2WAY防眩サンバイザー',
      'soft-silicone-car-squeegee-integrated-windshield-glass-scraper-tool-scratch-free-paint-safe-auto-washing-accessory-for-home-use': 'ワイド水切りワイパー',
      'soft-super-sports-shock-absorption-sweat-absorbent-sockliner-with-massage-function': '快適マジックインソール', 'car-phone-holder-in-car-dashboard': '360°マルチクリップ車載スマホホルダー',
      'waterproof-film-for-car-rearview-mirror': 'クリアビューレインガードフィルム', 'crystal-combination-glass-nail-file': 'ナノガラス爪やすり',
      'outdoor-warming-heated-blanket-shawl': '3WAY着る電気ブランケット', 'vehicle-mounted-storage-of-car-door-storage-box': '高見えレザードアポケット（推定）', '': 'トップページ'}
P(''); P('■ 着いたページごと（12/04〜12/17・来訪 400 以上）: ページ｜来訪｜カートに入れた｜決済画面→購入｜来た100人の購入｜すぐ帰った｜平均の滞在')
tot = [0, 0, 0, 0]
for r in R('lp14'):
    s, c, k, d = I(r['sessions']), I(r['sessions_with_cart_additions']), I(r['sessions_that_reached_checkout']), I(r['sessions_that_completed_checkout'])
    tot = [tot[0] + s, tot[1] + c, tot[2] + k, tot[3] + d]
    if s < 400: continue
    nm = NM.get(r['landing_page_path'].replace('/products/', '').strip('/'), r['landing_page_path'][:40])
    P(f"  {nm}｜{s:,}｜{c/s:.1%}｜{d/k:.0%}（{d}/{k}）｜{d/s*100:.2f}｜{float(r['bounce_rate']):.0%}｜{float(r['average_session_duration']):.0f}秒")
P(''); P('■ 端末×入口（同じ14日・来訪 150 以上）: 端末｜入口｜来訪｜カートに入れた｜決済画面→購入｜来た100人の購入｜すぐ帰った')
for r in R('os14'):
    s, c, k, d = I(r['sessions']), I(r['sessions_with_cart_additions']), I(r['sessions_that_reached_checkout']), I(r['sessions_that_completed_checkout'])
    if s < 150: continue
    P(f"  {r['session_device_os']}｜{r['referrer_name'] or '入口なし'}｜{s:,}｜{c/s:.1%}｜{(d/k if k else 0):.0%}（{d}/{k}）｜{d/s*100:.2f}｜{float(r['bounce_rate']):.0%}")
# 決済画面まで来て買わなかった人（14日・全体）
s, c, k, d = [sum(I(r[x]) for r in R('os14')) for x in ('sessions', 'sessions_with_cart_additions', 'sessions_that_reached_checkout', 'sessions_that_completed_checkout')]
P(''); P(f"■ 14日の合計（端末×入口の行の合計）: 来訪 {s:,}・カート {c:,}（{c/s:.1%}）・決済画面 {k:,}・購入 {d:,}（{d/s:.2%}）・決済画面まで来て買わなかった {k-d:,}人＝1日 {(k-d)/14:.0f}人（{1-d/k:.0%}）")
P(f"   カートに入れなかった人 {s-c:,}＝1日 {(s-c)/14:,.0f}人（{1-c/s:.0%}）")
open('cvr_check_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
