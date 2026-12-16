# -*- coding: utf-8 -*-
"""12/16 22:35 ユーザー「何でこんな高いと思う？」: 健康サンダルv2 の 1,000回見せる値段を
「届いた相手（年代×性別・配置）の分」と「同じ相手の中での高さ」に分ける。今日 0時〜22:35・途中の数字。
数字は保存した取得結果から読む。"""
import json, collections
f = lambda v: float(v) if v not in ('null', '') else 0.0
def load(fn):
    rows = []
    for l in json.load(open(fn))['data']['data'].splitlines()[1:]:
        p = l.strip().split(',')
        rows.append((p[0], (p[1], p[2]), f(p[3]), f(p[4]), f(p[5])))
    return rows
out = []; P = out.append
SAN = '健康サンダルv2'
def split(fn, label, order=None):
    rows = load(fn)
    me = collections.defaultdict(lambda: [0, 0, 0]); ot = collections.defaultdict(lambda: [0, 0, 0])
    for c, k, co, im, cl in rows:
        t = me if c == SAN else ot
        t[k][0] += co; t[k][1] += im; t[k][2] += cl
    mc = sum(v[0] for v in me.values()); mi = sum(v[1] for v in me.values())
    oc = sum(v[0] for v in ot.values()); oi = sum(v[1] for v in ot.values())
    # 同じ相手にほかの広告の値段を当てた値（顔ぶれの分）
    exp = sum(v[1] * (ot[k][0] / ot[k][1]) for k, v in me.items() if ot[k][1] > 0)
    cov = sum(v[1] for k, v in me.items() if ot[k][1] > 0)
    cpm_me = mc / mi * 1000; cpm_ot = oc / oi * 1000; cpm_mix = exp / cov * 1000
    P(f"■ {label}"); P(f"健康サンダルv2 {cpm_me:,.0f}円（広告費 {mc:,.0f}・表示 {mi:.0f}）｜ほかの広告（今日）{cpm_ot:,.0f}円")
    P(f"ほかの広告が健康サンダルv2 と同じ相手に出したとしたら {cpm_mix:,.0f}円 → 相手の分 ×{cpm_mix/cpm_ot:.2f}・同じ相手の中での高さ ×{cpm_me/cpm_mix:.2f}（合わせて ×{cpm_me/cpm_ot:.2f}）")
    P('  区分｜健康サンダルv2 の表示の割合（ほかの広告の割合）｜健康サンダルv2 の値段｜ほかの広告の値段')
    for k, v in sorted(me.items(), key=lambda x: -x[1][0])[:8]:
        if v[1] < 5: continue
        o = ot[k]
        P(f"  {k[0]} {k[1]}｜{v[1]/mi:.0%}（{o[1]/oi:.0%}）｜{v[0]/v[1]*1000:,.0f}円｜{(o[0]/o[1]*1000 if o[1] else 0):,.0f}円")
    return me, ot
me, ot = split('meta_agegender_today_2235_raw.json', '年代×性別')
mi = sum(v[1] for v in me.values()); oi = sum(v[1] for v in ot.values())
old = lambda t, tot: sum(v[1] for k, v in t.items() if k[0] in ('45-54', '55-64', '65+')) / tot
P(f"45歳以上の表示の割合: 健康サンダルv2 {old(me, mi):.0%}・ほかの広告 {old(ot, oi):.0%}｜女性65歳以上だけで広告費の {me[('65+','female')][0]/sum(v[0] for v in me.values()):.0%}")
P('')
split('meta_placement_today_2235_raw.json', '配置')
P('')
P('■ 今日のキャンペーンごとの 1,000回見せる値段（年代×性別の取得から）')
camp = collections.defaultdict(lambda: [0, 0, 0])
for c, k, co, im, cl in load('meta_agegender_today_2235_raw.json'):
    camp[c][0] += co; camp[c][1] += im; camp[c][2] += cl
for c, v in sorted(camp.items(), key=lambda x: -(x[1][0] / x[1][1] if x[1][1] else 0)):
    if v[1] < 100: continue
    P(f"  {c}｜{v[0]/v[1]*1000:,.0f}円｜クリック率 {v[2]/v[1]:.2%}｜1人呼ぶ値段 {(v[0]/v[2] if v[2] else 0):,.0f}円｜表示 {v[1]:.0f}")
open('sandal_cpm_1216.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
