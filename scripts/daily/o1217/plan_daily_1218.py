# -*- coding: utf-8 -*-
"""12/18 朝の一覧（毎日版・12/17〜12/29 の試し）。前日＝12/17 の終日・7日＝12/11〜12/17。
入力: o1217/an1218_out.json（商品の前日・7日の倍率＝w1217.py の積み直し）・data/daily/daily_ad.csv・data/budget-snapshots.csv（その日の最終の日予算＝翌日の全体スナップショット）。
決まり: 上げる＝前日 1.5 以上 かつ 7日 1.5 以上 かつ 7日の消化 95% 以上 → +2割／下げる＝前日 1.25 未満 かつ 7日 1.5 未満 → −2割／逆向き → 動かさない。
4-2（上げた次の終日が 1.25 以下なら上げる前に戻す）・出して10日以内（3-A・基準5・6）はそのまま。数字はファイルから読む。"""
import csv, json, collections, datetime, os
os.chdir('/home/user/LOOana')
OUT = {o['n']: o for o in json.load(open('scripts/daily/o1217/an1218_out.json'))}
SN = collections.defaultdict(dict)
for r in csv.DictReader(open('data/budget-snapshots.csv', encoding='utf-8')):
    if len(r['snapshot_date']) == 10: SN[r['snapshot_date']][(r['campaign'], r['adset'])] = int(r['daily_budget'])
AD = collections.defaultdict(dict)
for d, c, v in csv.reader(open('data/daily/daily_ad.csv', encoding='utf-8')):
    if d[:4] == '2026': AD[c][d] = int(v)
D7 = [(datetime.date(2026, 12, 17) - datetime.timedelta(i)).isoformat() for i in range(6, -1, -1)]
nxt = lambda d: (datetime.date.fromisoformat(d) + datetime.timedelta(1)).isoformat()
# 商品 → （売上の表の名前, 広告費のキャンペーン名, 予算の記録のキャンペーン名）
PR = [('ナノガラス脱毛パッド', ['ナノガラス脱毛パッド'], ['ナノガラス脱毛パッド']), ('伸縮ガラスクリーナー', ['伸縮ガラスクリーナー'], ['伸縮ガラスクリーナー']),
      ('スマートノーズEMS美顔器', ['スマートノーズEMS美顔器v2'], ['スマートノーズEMS美顔器']), ('4-in-1マルチクリーナー', ['4-in-1マルチクリーナー'], ['4-in-1マルチクリーナー']),
      ('W固定スマホ車載ホルダー', ['W固定スマホ車載ホルダー'], ['W固定スマホ車載ホルダー']), ('ワイド水切りワイパー', ['ワイド水切りワイパー'], ['ワイド水切りワイパー']),
      ('2WAY防眩サンバイザー', ['2WAY防眩サンバイザー'], ['2WAY防眩サンバイザー']), ('クリアビューレインガードフィルム', ['クリアビューレインガードフィルムv2'], ['クリアビューレインガードフィルムv2']),
      ('360°マルチクリップ車載スマホホルダー', ['360°マルチクリップ車載スマホホルダー'], ['360°マルチクリップ車載スマホホルダー'])]
out = []
def P(s=''): print(s); out.append(s)
P('# 12/18 朝の一覧（毎日版）。前日＝12/17 の終日・7日＝12/11〜12/17。7日の消化＝7日の広告費 ÷ その日ごとの最終の日予算の合計（12/14 は Meta の障害で 13〜18時台の配信がほぼ止まった日＝除いた数字も並べる）')
P('商品｜今の日予算｜前日の倍率（個数）｜7日の倍率｜7日の消化（12/14 を除く）｜判定')
for n, cs, bs in PR:
    o = OUT[n]; m1, m7 = o['m1'], o['m7']
    sp = {d: sum(AD[c].get(d, 0) for c in cs) for d in D7}; bu = {d: sum(v for (c, a), v in SN[nxt(d)].items() if c in bs) for d in D7}
    assert all(nxt(d) in SN for d in D7)
    c7 = sum(sp.values()) / sum(bu.values()); c6 = sum(v for d, v in sp.items() if d != '2026-12-14') / sum(v for d, v in bu.items() if d != '2026-12-14')
    now = sum(v for (c, a), v in SN['2026-12-18'].items() if c in bs)
    if m1 >= 1.5 and m7 >= 1.5: j = f'上げる（+2割＝{now:,} → {round(now*1.2):,}）' if c7 >= 0.95 else (f'上げる側だが7日の消化 {c7:.1%} が 95% 未満 → 動かさない' + ('（12/14 を除くと 95% 以上）' if c6 >= 0.95 else ''))
    elif m1 < 1.25 and m7 < 1.5: j = f'下げる（−2割＝{now:,} → {round(now*0.8):,}）'
    else: j = '逆向き → 動かさない' if (m1 >= 1.5) != (m7 >= 1.5) or (m1 < 1.25) != (m7 < 1.5) else '動かさない（どちらの線にも当たらない）'
    P(f"{n}｜{now:,}円｜{m1:.2f}（{o['q1']}個）｜{m7:.2f}｜{c7:.1%}（{c6:.1%}）｜{j}")
# ---- カタログ全部（テスト）: 印つきの注文（utm_campaign 6966272711008）の粗利 ÷ 広告費。原価は w1217.py の原価表（COST・VARC）から ----
import io, contextlib, re
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1217.py').read(), g)
COST, VARC = g['COST'], g['VARC']
def short(t): return re.sub(r'【[^】]*】', '', t).replace('LOOTY', '').strip()
def ccost(n, v):
    if n == 'ナノガラス脱毛パッド': return 757 if ('ホワイト' in v or 'グリーン' in v) else 740
    if n == 'むくみ取りかっさ': return {'シルバー': 1149, 'アメジスト': 1186, 'ピンク': 858}[v]
    if n == '壁掛けディスペンサー': return 2604 if '3本' in v else 2114
    if n == 'クリア仕上げガラスクロス': return {'ブラック / 20x30cm': 717, 'ブラック / 30x30cm': 757, 'グレー / 30x30cm': 757, 'グレー / 20x30cm': 836}[v]
    assert n in COST and n not in VARC, (n, v)
    return COST[n]
def cat(fn):
    o = s = k = 0; items = []
    for t, v, od, gr, di, q in json.load(open(fn))['rows']:
        if not t: continue
        n = short(t)
        if n.startswith('VIP特典'): continue
        s += int(gr) + int(di)
        if n == '優先配送': continue           # 有料の優先配送（原価 0）。売上には入れる
        k += ccost(n, v) * int(q); o += int(od); items.append(f'{n} {q}個')
    return o, s, k, items
CN = ['カタログ全部（テスト）', 'カタログ全部（テスト） 夏以外']
o1, s1, k1, it1 = cat('scripts/daily/o1217/utm_cat_prod_1217_raw.json'); o7, s7, k7, it7 = cat('scripts/daily/o1217/utm_cat_prod_1211_1217_raw.json')
a1 = sum(AD[c].get(D7[-1], 0) for c in CN); a7 = sum(AD[c].get(d, 0) for c in CN for d in D7)
bu = {d: sum(v for (c, a), v in SN[nxt(d)].items() if c in CN) for d in D7}; c7 = a7 / sum(bu.values()); now = sum(v for (c, a), v in SN['2026-12-18'].items() if c in CN)
m1 = (s1 - k1) / a1; m7 = (s7 - k7) / a7
if m1 >= 1.5 and m7 >= 1.5: j = f'上げる（+2割＝{now:,} → {round(now*1.2):,}）' if c7 >= 0.95 else f'上げる側だが7日の消化 {c7:.1%} が 95% 未満 → 動かさない'
elif m1 < 1.25 and m7 < 1.5: j = f'下げる（−2割＝{now:,} → {round(now*0.8):,}）'
else: j = '逆向き → 動かさない' if (m1 >= 1.5) != (m7 >= 1.5) or (m1 < 1.25) != (m7 < 1.5) else '動かさない（どちらの線にも当たらない）'
P(f"カタログ全部（テスト）〔印つきの注文〕｜{now:,}円｜{m1:.2f}（{o1}注文・売上 {s1:,}・原価 {k1:,}・広告費 {a1:,}・利益 {s1-k1-a1:+,}｜{'・'.join(it1)}）｜{m7:.2f}（{o7}注文・売上 {s7:,}・原価 {k7:,}・広告費 {a7:,}・利益 {s7-k7-a7:+,}）｜{c7:.1%}｜{j}")
open('scripts/daily/o1217/plan_daily_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
