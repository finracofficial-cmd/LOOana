# 12/19 09時台 ユーザー「ゆまくは呼ぶ値段が高いのはなぜ？」
# 油膜除去＆撥水ガラスクリーナー（12/18 17:53〜12/19 09時ごろ）の1人呼ぶ値段を、見せる値段（相手の分・同じ相手の中）と押す割合に分ける
import json, collections, math
d = json.load(open('meta_agegender_1218_1219_raw.json'))['data']['data'].splitlines()[1:]
R = []
for l in d:
    p = l.strip().split(',')
    R.append((p[0], p[1], p[2], float(p[3]), float(p[4]), float(p[5]) if p[5] != 'null' else 0, float(p[6]) if p[6] != 'null' else 0))
def agg(rows):
    c = sum(r[3] for r in rows); i = sum(r[4] for r in rows); k = sum(r[5] for r in rows); v = sum(r[6] for r in rows)
    return c, i, k, v
TGT = '油膜除去＆撥水ガラスクリーナー'
EXC = {TGT, 'カタログ全部（テスト）'}
out = []
def line(name, rows):
    c, i, k, v = agg(rows)
    out.append(f"{name}: 広告費 {c:,.0f}・表示 {i:,.0f}・クリック {k:.0f}・1,000回 {c/i*1000:,.0f}円・押す割合 {k/i:.2%}・1人 {c/k:,.0f}円・3秒まで見た {v/i:.1%}・見た人が押す {k/v:.1%}")
line('油膜除去＆撥水ガラスクリーナー', [r for r in R if r[0] == TGT])
line('ソーラー充電式トランクセンサーライト', [r for r in R if r[0] == 'ソーラー充電式トランクセンサーライト'])
line('ほかの広告（カタログを除く）', [r for r in R if r[0] not in EXC])
# 相手の分: 油膜の区分ごとの表示の割合に、ほかの広告の区分ごとの値を当てる
seg_o = collections.defaultdict(lambda: [0, 0, 0, 0]); seg_t = collections.defaultdict(lambda: [0, 0, 0, 0])
for r in R:
    key = (r[1], r[2])
    tgt = seg_t if r[0] == TGT else (seg_o if r[0] not in EXC else None)
    if tgt is None: continue
    for j, x in enumerate(r[3:]): tgt[key][j] += x
ct, it, kt, vt = agg([r for r in R if r[0] == TGT])
co, io, ko, vo = agg([r for r in R if r[0] not in EXC])
exp_c = exp_k = exp_v = 0
for key, (c, i, k, v) in seg_t.items():
    o = seg_o.get(key)
    if not o or o[1] == 0: continue
    exp_c += i * o[0] / o[1]; exp_k += i * o[2] / o[1]; exp_v += i * o[3] / o[1]
cpm_t, cpm_o, cpm_mix = ct/it*1000, co/io*1000, exp_c/it*1000
ctr_t, ctr_o, ctr_mix = kt/it, ko/io, exp_k/it
out.append(f"見せる値段: 油膜 ÷ ほか ×{cpm_t/cpm_o:.2f} ＝ 相手の分 ×{cpm_mix/cpm_o:.2f} × 同じ相手の中 ×{cpm_t/cpm_mix:.2f}")
out.append(f"押す割合: 油膜 ÷ ほか ×{ctr_t/ctr_o:.2f} ＝ 相手の分 ×{ctr_mix/ctr_o:.2f} × 同じ相手の中 ×{ctr_t/ctr_mix:.2f}（同じ相手にほかの広告並みに押されていたら {exp_k:.1f}クリック → 実際 {kt:.0f}）")
out.append(f"1人呼ぶ値段: 油膜 {ct/kt:.0f}円 ↔ ほか {co/ko:.0f}円 ×{(ct/kt)/(co/ko):.2f} ＝ 見せる値段 ×{cpm_t/cpm_o:.2f} ÷ 押す割合 ×{ctr_t/ctr_o:.2f}")
out.append(f"3秒まで見た: 油膜 {vt/it:.1%} ↔ 同じ相手のほかの動画 {exp_v/it:.1%}／見た人が押す: 油膜 {kt/vt:.1%} ↔ {exp_k/exp_v:.1%}")
old = sum(seg_t[k][1] for k in seg_t if k[0] in ('45-54', '55-64', '65+')) / it
oldo = sum(r[4] for r in R if r[0] not in EXC and r[1] in ('45-54', '55-64', '65+')) / io
male = sum(seg_t[k][1] for k in seg_t if k[1] == 'male') / it
maleo = sum(r[4] for r in R if r[0] not in EXC and r[2] == 'male') / io
out.append(f"届いた相手: 45歳以上の表示 {old:.0%}（ほか {oldo:.0%}）・男性 {male:.0%}（ほか {maleo:.0%}）")
# クリック数のぶれ（±2σ）
lo, hi = kt - 2*math.sqrt(kt), kt + 2*math.sqrt(kt)
out.append(f"クリック {kt:.0f} のぶれ（±2σ）{lo:.0f}〜{hi:.0f} → 1人 {ct/hi:.0f}〜{ct/lo:.0f}円")
open('oil_cpc_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
