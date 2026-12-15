# -*- coding: utf-8 -*-
"""12/15 ユーザー「倍率高い商品はなんで高いの？って事を深掘りすればいいのか」
広告セットごと（12/01〜12/14・Meta）に、見せる値段とクリック率を「届いた相手（年代×性別）の違いの分」と「同じ相手の中での違いの分」に分ける。
相手の違いの分 ＝ その広告セットの相手の割合に、アカウント全体の同じ年代×性別の値を当てたもの ÷ アカウント全体の値
同じ相手の中の分 ＝ 実際 ÷ 相手の違いの分で出した値
倍率・来た100人の注文などは start_1215.txt（start_here.py が utm と Shopify から出したもの）をそのまま読む。"""
import json, collections, re
raw = json.load(open('meta_adset_agegender_1201_1214_raw.json', encoding='utf-8'))
txt = raw['data']['data'] if isinstance(raw['data'], dict) else json.loads(raw['data'])['data']
rows = []
for line in txt.split('\n')[1:]:
    p = [x.strip() for x in line.split(',')]
    if len(p) != 7: continue
    camp, adset, age, gen, cost, imp, clk = p
    f = lambda x: 0.0 if x in ('null', '') else float(x)
    if age in ('Unknown',) or gen == 'unknown': continue   # 年代・性別が分からない分は除く（広告費の 1% 未満）
    rows.append((adset, age, gen, f(cost), f(imp), f(clk)))
cell = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
for a, age, g, c, i, k in rows:
    if a == 'カタログ全部（テスト）': continue
    cell[(age, g)][0] += c; cell[(age, g)][1] += i; cell[(age, g)][2] += k
T = [sum(v[j] for v in cell.values()) for j in range(3)]
acpm, actr = T[0] / T[1] * 1000, T[2] / T[1]
cpm = {k: v[0] / v[1] * 1000 for k, v in cell.items() if v[1] > 0}
ctr = {k: v[2] / v[1] for k, v in cell.items() if v[1] > 0}
by = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0, 0.0]))
for a, age, g, c, i, k in rows:
    by[a][(age, g)][0] += c; by[a][(age, g)][1] += i; by[a][(age, g)][2] += k
# start_1215.txt の表を読む
st = {}
for line in open('../../o1214/start_1215.txt', encoding='utf-8'):
    p = [x.strip() for x in line.split('｜')]
    if len(p) >= 9 and re.match(r'^[\d.]+$', p[2] or ''):
        name = p[0].replace('（主）', '')
        st[p[0]] = dict(ratio=float(p[2]), click=p[5], buy=p[6], gp=p[7], keep=p[8])
NAME = {'伸縮ガラスクリーナー': '伸縮ガラスクリーナー（主）', 'W固定スマホ車載ホルダー': 'W固定スマホ車載ホルダー（主）',
        'スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器 v2', 'クリアビューレインガードフィルムv2': 'クリアビューレインガードフィルム v2'}
out = [f"アカウント全体（カタログを除く）: 見せる値段 {acpm:,.0f}円・クリック率 {actr:.2%}・1人呼ぶ値段 {T[0] / T[2]:.0f}円",
       '広告セット｜倍率(14日)｜見せる値段（全体比 ＝ 相手の分 × 同じ相手の中）｜クリック率（全体比 ＝ 相手の分 × 同じ相手の中）｜45歳以上の割合（表示）｜男性の割合（表示）｜1人呼ぶ値段｜来た100人の注文｜1注文の粗利｜残る粗利']
res = []
for a, cs in by.items():
    S = [sum(v[j] for v in cs.values()) for j in range(3)]
    if S[0] < 30000 or a == 'カタログ全部（テスト）': continue
    m_cpm = sum(v[1] / S[1] * cpm[k] for k, v in cs.items() if k in cpm)
    m_ctr = sum(v[1] / S[1] * ctr[k] for k, v in cs.items() if k in ctr)
    r_cpm, r_ctr = S[0] / S[1] * 1000, S[2] / S[1]
    old = sum(v[1] for k, v in cs.items() if k[0] in ('45-54', '55-64', '65+')) / S[1]
    male = sum(v[1] for k, v in cs.items() if k[1] == 'male') / S[1]
    s = st.get(NAME.get(a, a), {})
    res.append((s.get('ratio', 0), a, f"{a}｜{s.get('ratio', '—')}｜{r_cpm:,.0f}円（×{r_cpm / acpm:.2f} ＝ {m_cpm / acpm:.2f} × {r_cpm / m_cpm:.2f}）｜{r_ctr:.2%}（×{r_ctr / actr:.2f} ＝ {m_ctr / actr:.2f} × {r_ctr / m_ctr:.2f}）｜{old:.0%}｜{male:.0%}｜{S[0] / S[2]:.0f}円｜{s.get('buy', '—')}｜{s.get('gp', '—')}｜{s.get('keep', '—')}"))
for _, _, l in sorted(res, reverse=True): out.append(l)
out.append('')
out.append('年代×性別ごとの アカウント全体の 見せる値段｜クリック率｜1人呼ぶ値段')
for k in sorted(cpm):
    if cell[k][0] > 20000: out.append(f"  {k[0]} {k[1]}: {cpm[k]:,.0f}円｜{ctr[k]:.2%}｜{cell[k][0] / cell[k][2]:.0f}円（広告費 {cell[k][0]:,.0f}）")
open('whyhigh_1215.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
