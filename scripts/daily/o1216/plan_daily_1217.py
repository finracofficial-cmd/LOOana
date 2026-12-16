# -*- coding: utf-8 -*-
"""12/17 朝の一覧（毎日版・12/16〜12/29 の試し）。前日＝12/16 の終日・7日＝12/10〜12/16。
入力: o1216/an1217_out.json（商品の前日・7日の倍率＝w1216.py の積み直し）・data/daily/daily_ad.csv・data/budget-snapshots.csv（その日の最終の日予算＝翌日の全体スナップショット）。
決まり: 上げる＝前日 1.5 以上 かつ 7日 1.5 以上 かつ 7日の消化 95% 以上 → +2割／下げる＝前日 1.25 未満 かつ 7日 1.5 未満 → −2割／逆向き → 動かさない。
4-2（上げた次の終日が 1.25 以下なら上げる前に戻す）・出して10日以内（3-A・基準5・6）はそのまま。数字はファイルから読む。"""
import csv, json, collections, datetime, os
os.chdir('/home/user/LOOana')
OUT = {o['n']: o for o in json.load(open('scripts/daily/o1216/an1217_out.json'))}
SN = collections.defaultdict(dict)
for r in csv.DictReader(open('data/budget-snapshots.csv', encoding='utf-8')):
    if len(r['snapshot_date']) == 10: SN[r['snapshot_date']][(r['campaign'], r['adset'])] = int(r['daily_budget'])
AD = collections.defaultdict(dict)
for d, c, v in csv.reader(open('data/daily/daily_ad.csv', encoding='utf-8')):
    if d[:4] == '2026': AD[c][d] = int(v)
D7 = [(datetime.date(2026, 12, 16) - datetime.timedelta(i)).isoformat() for i in range(6, -1, -1)]
nxt = lambda d: (datetime.date.fromisoformat(d) + datetime.timedelta(1)).isoformat()
# 商品 → （売上の表の名前, 広告費のキャンペーン名, 予算の記録のキャンペーン名）
PR = [('ナノガラス脱毛パッド', ['ナノガラス脱毛パッド'], ['ナノガラス脱毛パッド']), ('伸縮ガラスクリーナー', ['伸縮ガラスクリーナー'], ['伸縮ガラスクリーナー']),
      ('スマートノーズEMS美顔器', ['スマートノーズEMS美顔器v2'], ['スマートノーズEMS美顔器']), ('4-in-1マルチクリーナー', ['4-in-1マルチクリーナー'], ['4-in-1マルチクリーナー']),
      ('W固定スマホ車載ホルダー', ['W固定スマホ車載ホルダー'], ['W固定スマホ車載ホルダー']), ('ワイド水切りワイパー', ['ワイド水切りワイパー'], ['ワイド水切りワイパー']),
      ('2WAY防眩サンバイザー', ['2WAY防眩サンバイザー'], ['2WAY防眩サンバイザー']), ('クリアビューレインガードフィルム', ['クリアビューレインガードフィルムv2'], ['クリアビューレインガードフィルムv2']),
      ('360°マルチクリップ車載スマホホルダー', ['360°マルチクリップ車載スマホホルダー'], ['360°マルチクリップ車載スマホホルダー'])]
out = []
def P(s=''): print(s); out.append(s)
P('# 12/17 朝の一覧（毎日版）。前日＝12/16 の終日・7日＝12/10〜12/16。7日の消化＝7日の広告費 ÷ その日ごとの最終の日予算の合計（12/14 は Meta の障害で 13〜18時台の配信がほぼ止まった日＝除いた数字も並べる）')
P('商品｜今の日予算｜前日の倍率（個数）｜7日の倍率｜7日の消化（12/14 を除く）｜判定')
for n, cs, bs in PR:
    o = OUT[n]; m1, m7 = o['m1'], o['m7']
    sp = {d: sum(AD[c].get(d, 0) for c in cs) for d in D7}; bu = {d: sum(v for (c, a), v in SN[nxt(d)].items() if c in bs) for d in D7}
    assert all(nxt(d) in SN for d in D7)
    c7 = sum(sp.values()) / sum(bu.values()); c6 = sum(v for d, v in sp.items() if d != '2026-12-14') / sum(v for d, v in bu.items() if d != '2026-12-14')
    now = sum(v for (c, a), v in SN['2026-12-17'].items() if c in bs)
    if m1 >= 1.5 and m7 >= 1.5: j = f'上げる（+2割＝{now:,} → {round(now*1.2):,}）' if c7 >= 0.95 else (f'上げる側だが7日の消化 {c7:.1%} が 95% 未満 → 動かさない' + ('（12/14 を除くと 95% 以上）' if c6 >= 0.95 else ''))
    elif m1 < 1.25 and m7 < 1.5: j = f'下げる（−2割＝{now:,} → {round(now*0.8):,}）'
    else: j = '逆向き → 動かさない' if (m1 >= 1.5) != (m7 >= 1.5) or (m1 < 1.25) != (m7 < 1.5) else '動かさない（どちらの線にも当たらない）'
    P(f"{n}｜{now:,}円｜{m1:.2f}（{o['q1']}個）｜{m7:.2f}｜{c7:.1%}（{c6:.1%}）｜{j}")
open('scripts/daily/o1216/plan_daily_1217.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
