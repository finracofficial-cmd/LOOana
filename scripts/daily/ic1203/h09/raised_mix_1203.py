# -*- coding: utf-8 -*-
"""12/03 ユーザー「広告費あげたことで微妙な層に広告届いてる感じなのかな？」→ 確かめられる分だけ確かめる。
昨夜（00:26〜00:28）予算を上げた4本について、今日（0時〜10:1x・取得 10:14）と、その前の10日（11/23〜12/02）を比べる。
① 性別×年代・配置の割合が変わったか（変わった分）と、同じ区分の中でクリック率が変わったか（中の分）
② 1人あたりの表示回数（表示÷リーチ・日ごと）＝増えた表示が「同じ人にくり返し」か「別の人へ」か
入力: raised_agegender_1203_raw・raised_placement_1203_raw・raised_reach_1126_1203_raw（今日）／../ctr/agegender_*・placement_*（11/23〜29・11/30〜12/02）"""
import json, collections, math, os
D = os.path.dirname(os.path.abspath(__file__)) + '/'
RAISED = ['ナノガラス脱毛パッド', '2WAY防眩サンバイザー', '4-in-1マルチクリーナー', '360°マルチクリップ車載スマホホルダー']
def rows(f):
    d = json.load(open(f, encoding='utf-8'))['data']['data']; head, *body = d.split('\n'); cols = head[head.index('{') + 1:head.index('}')].split(',')
    return [dict(zip(cols, l.strip().split(','))) for l in body if len(l.strip().split(',')) == len(cols)]
num = lambda v: 0.0 if v in (None, '', 'null') else float(v)
out = []
def P(s=''): print(s); out.append(s)
def split(today, base_files, key, lab):
    B = collections.defaultdict(lambda: [0.0, 0.0]); A = collections.defaultdict(lambda: [0.0, 0.0])
    for f in base_files:
        for r in rows(f):
            if r['adcampaign_name'] in RAISED: B[(r['adcampaign_name'], key(r))][0] += num(r['impressions']); B[(r['adcampaign_name'], key(r))][1] += num(r['link_clicks'])
    for r in rows(today):
        if r['adcampaign_name'] in RAISED: A[(r['adcampaign_name'], key(r))][0] += num(r['impressions']); A[(r['adcampaign_name'], key(r))][1] += num(r['link_clicks'])
    P(f'■ {lab}: 今日（0時〜10:1x）↔ 11/23〜12/02')
    T = [0.0, 0.0, 0.0]
    for c in RAISED:
        bi = sum(v[0] for (cc, _), v in B.items() if cc == c); bk = sum(v[1] for (cc, _), v in B.items() if cc == c)
        ai = sum(v[0] for (cc, _), v in A.items() if cc == c); ak = sum(v[1] for (cc, _), v in A.items() if cc == c)
        e_camp = ai * bk / bi
        e_cell = sum(v[0] * (B[(c, s)][1] / B[(c, s)][0] if B[(c, s)][0] >= 200 else bk / bi) for (cc, s), v in A.items() if cc == c)
        band = 2 * math.sqrt(1 / max(ak, 1) + 1 / bk)
        P(f'  {c}: クリック率 {bk/bi:.2%} → {ak/ai:.2%}（{ak/e_camp-1:+.0%}・ぶれ±{band:.0%}・今日のクリック {ak:.0f}）＝ 割合が変わった分 {e_cell/e_camp-1:+.0%} × 同じ区分の中 {ak/e_cell-1:+.0%}')
        T[0] += ak; T[1] += e_camp; T[2] += e_cell
        top = sorted({s for (cc, s) in A if cc == c}, key=lambda s: -A[(c, s)][0])[:4]
        P('     表示の割合（今日の上位4つ・前 → 今日）: ' + '・'.join(f"{s} {B[(c, s)][0]/bi:.0%} → {A[(c, s)][0]/ai:.0%}" for s in top))
    P(f'  4本の合計: 実際のクリック {T[0]:.0f} ↔ 前のクリック率のままなら {T[1]:.0f}（{T[0]/T[1]-1:+.0%}）＝ 割合が変わった分 {T[2]/T[1]-1:+.1%} × 同じ区分の中 {T[0]/T[2]-1:+.1%}')
split(D + 'raised_agegender_1203_raw.json', [D + '../ctr/agegender_1123_1129_raw.json', D + '../ctr/agegender_1130_1202_raw.json'], lambda r: f"{r.get('Gender', r.get('gender'))} {r.get('Age', r.get('age'))}", '① 性別×年代')
split(D + 'raised_placement_1203_raw.json', [D + '../ctr/placement_1123_1129_raw.json', D + '../ctr/placement_1130_1202_raw.json'], lambda r: f"{r['publisher_platform']}/{r['platform_position']}", '① 配置')
P('■ ② 1人あたりの表示回数（表示÷リーチ・その日の中）: 11/26〜12/02 の日ごと → 今日（0時〜10:1x）')
R = collections.defaultdict(dict)
for r in rows(D + 'raised_reach_1126_1203_raw.json'): R[r['adcampaign_name']][r['date']] = (num(r['impressions']), num(r['reach']))
for c in RAISED:
    ds = sorted(R[c]); prev = [R[c][d][0] / R[c][d][1] for d in ds if d < '2026-12-03']; t = R[c]['2026-12-03']
    P(f"  {c}: {min(prev):.2f}〜{max(prev):.2f} → 今日 {t[0]/t[1]:.2f}（表示 {t[0]:,.0f}・届いた人 {t[1]:,.0f}）")
P('  ※ 1日の中の数字。「前の日までに見たことのある人か」はこの数字からは分からない')
open(D + 'raised_mix_1203.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
