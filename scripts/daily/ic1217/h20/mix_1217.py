# -*- coding: utf-8 -*-
"""12/17 20時台: ナノガラス脱毛パッド２・スマートノーズEMS美顔器v2 が、今日どの配信面・年代に出ていたか（1日ごと・12/13〜12/17。12/17 は途中）。
時間ごと×年代は Meta から取れないので、午後だけの中身は分からない。数字は保存した取得結果から読む。"""
import json, csv, collections, math
f = lambda v: float(v) if v not in ('null', '', None) else 0.0
def rows(fn): return [next(csv.reader([l.strip()])) for l in json.load(open(fn))['data']['data'].splitlines()[1:]]
PL = rows('meta_two_placement_1213_1217_raw.json'); AG = rows('meta_two_agegender_1213_1217_raw.json')
out = []; P = out.append
for ad in ('ナノガラス脱毛パッド２', 'スマートノーズEMS美顔器v2'):
    P(f'■ {ad}（日｜広告費｜クリック｜Meta のカート｜カート÷クリック｜リールの広告費の割合｜18〜34歳の割合｜うち18〜24歳の男性）')
    for d in sorted({r[0] for r in PL}):
        p = [r for r in PL if r[0] == d and r[1] == ad]; a = [r for r in AG if r[0] == d and r[1] == ad]
        c = sum(f(r[4]) for r in p); ck = sum(f(r[6]) for r in p); atc = sum(f(r[7]) for r in p)
        reels = sum(f(r[4]) for r in p if r[3] == 'instagram_reels')
        ca = sum(f(r[4]) for r in a); y = sum(f(r[4]) for r in a if r[2] in ('18-24', '25-34')); ym = sum(f(r[4]) for r in a if r[2] == '18-24' and r[3] == 'male')
        P(f"{d[5:]}｜{c:,.0f}｜{ck:.0f}｜{atc:.0f}｜{atc/ck:.1%}｜{reels/c:.0%}｜{y/ca:.0%}｜{ym/ca:.0%}")
    # 12/13〜12/16 の年代ごとのカート÷クリックを今日のクリックに当てる
    base = collections.defaultdict(lambda: [0, 0]); today = collections.defaultdict(lambda: [0, 0])
    for r in AG:
        if r[1] != ad: continue
        k = (r[2], r[3]); t = today if r[0] == '2026-12-17' else base
        t[k][0] += f(r[6]); t[k][1] += f(r[7])
    tb = [sum(v[i] for v in base.values()) for i in (0, 1)]; tt = [sum(v[i] for v in today.values()) for i in (0, 1)]
    exp_mix = sum(today[k][0] * (base[k][1] / base[k][0] if base[k][0] else 0) for k in today)
    P(f"  12/13〜16 のカート÷クリック {tb[1]/tb[0]:.1%} → 今日 {tt[1]/tt[0]:.1%}（クリック {tt[0]:.0f}・カート {tt[1]:.0f}）｜今日の年代の顔ぶれに前の4日の割合を当てた見込み {exp_mix:.1f}件（顔ぶれを変えない見込み {tt[0]*tb[1]/tb[0]:.1f}件）")
    for k in sorted(today, key=lambda k: -today[k][0])[:6]:
        b = base[k]; t = today[k]
        P(f"  {k[0]} {k[1]}: 今日 クリック {t[0]:.0f}・カート {t[1]:.0f}｜前の4日 {b[0]:.0f}・{b[1]:.0f}（{(b[1]/b[0] if b[0] else 0):.1%}）")
    P('')
open('mix_1217.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
