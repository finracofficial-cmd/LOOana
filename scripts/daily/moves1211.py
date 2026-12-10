# -*- coding: utf-8 -*-
"""12/11 定例: 予算の基準（CLAUDE.md 2026-11-12）と動画を足す基準（2026-11-14 仮）の当てはめ。
入力: o1210/an1211_out.json（商品別の倍率・消化）、data/budget-snapshots.csv（部分スナップショットは前の値に上書きして積む）、o1210/ad_level_1026_1210.txt（広告別）・o1116/ad_purchase_1115_1116.txt（11/15）・o1117/ad_purchase_1116_1117.txt（11/16）・o1118/ad_purchase_1117_1118.txt（11/17）・o1119/ad_purchase_1118_1119.txt（11/18）・o1120/ad_purchase_1119_1120.txt（11/19）・o1122/ad_purchase_1120_1122.txt（11/20）・o1122/ad_purchase_1122_1122.txt（11/22 確定）・o1124/ad_purchase_1122_1124.txt（11/22 確定）・o1125/ad_purchase_1124_1125.txt（11/24 確定）・o1125/ad_purchase_1125_1125.txt（11/25 確定）・o1126/ad_purchase_1125_1126.txt（11/25 確定）・o1128/ad_purchase_1126_1128.txt（11/26 確定）・o1129/ad_purchase_1128_1129.txt（11/28 確定）・o1129/ad_purchase_1129_1129.txt（11/29 確定）・o1130/ad_purchase_1129_1130.txt（11/29 確定）・o1201/ad_purchase_1130_1201.txt（11/30 確定）・o1202/ad_purchase_1201_1202.txt（12/01 確定）・o1203/ad_purchase_1202_1203.txt（12/02 確定）・o1208/ad_purchase_1207_1208.txt（12/07 確定）・o1209/ad_purchase_1208_1209.txt（12/08 確定）・o1210/ad_purchase_1209_1210.txt（12/09 確定・12/10）の広告別の Meta 購入計上"""
import csv, json, math, collections, datetime
# ---- 広告セットごとの予算の履歴（部分スナップショットを積む）と最後に変えた日 ----
SN = collections.OrderedDict()
for r in csv.DictReader(open('data/budget-snapshots.csv')):
    SN.setdefault(r['snapshot_date'], {})[(r['campaign'], r['adset'])] = int(r['daily_budget'])
state = {}; last = {}
for lab in sorted(SN):
    full = len(SN[lab]) >= 8          # 8行以上＝その時点の全体（それ未満は変わった行だけ）
    new = dict(SN[lab]) if full else {**state, **SN[lab]}
    for k in set(new) | set(state):
        if new.get(k) != state.get(k) and lab[:10] >= '2026-10-01' and state: last[k[0]] = lab[:10]
    state = new
# スナップショットの日付は「その時点の値」。日中の変更は変更した日（＝ラベルの日付）、00時台の全体スナップショットの差は前日の夜の変更
print('最後に予算を変えた日（キャンペーン単位・スナップショットのラベル）:')
for c in sorted(last, key=lambda c: last[c], reverse=True)[:20]: print(f'  {c}: {last[c]}')
OUT = {o['n']: o for o in json.load(open('scripts/daily/o1210/an1211_out.json'))}
# ---- ドア: いまの予算（11/12 に 8,000）になってからの消化 ----
AD = collections.defaultdict(dict)
for r in csv.DictReader(open('data/daily/daily_ad.csv')): AD[r['campaign']][r['date']] = float(r['cost'])
print('\n12/10 の消化（広告費 ÷ 12/10 の最終日予算）と倍率:')
for n, o in OUT.items():
    c = o['cons'][-1]
    if c is None and not o['a1']: continue
    print(f"  {n}: 広告 {o['a1']:,.0f} ÷ 日予算 {o['bud']:,} = {'—' if c is None else f'{c:.0f}%'} ／ 12/10 倍率 {'—' if o['m1'] is None else round(o['m1'],2)} ／ 12/09 {'—' if o['m0'] is None else round(o['m0'],2)} ／ 7日 {'—' if o['m7'] is None else round(o['m7'],2)}")
# ---- 動画を足す基準: 広告セットの配信の8割以上を1本の広告が使っている → その広告のクリック率を自分の過去と比べる ----
R = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))   # R[(camp,adset)][ (ad,date) ] = cost, imp, clk
for l in open('scripts/daily/o1210/ad_level_1026_1210.txt'):
    if l[0] == '#': continue
    d, c, a, ad, cost, imp, clk = l.strip().split(',')
    x = R[(c, a)][(ad, d)]; x[0] += int(cost); x[1] += int(imp); x[2] += int(clk)
def days(a, b):
    x = datetime.date.fromisoformat(a); out = []
    while x <= datetime.date.fromisoformat(b): out.append(x.isoformat()); x += datetime.timedelta(1)
    return out
R3, P7 = days('2026-12-08', '2026-12-10'), days('2026-12-01', '2026-12-07')
R7, P14 = days('2026-12-04', '2026-12-10'), days('2026-11-20', '2026-12-03')
active = {k for k, v in R.items() if any(d == '2026-12-10' and v[(ad, d)][0] > 200 for ad, d in v)}
print('\n動画を足す基準（直近3日 12/08〜12/10 ↔ 前7日 12/01〜12/07、直近7日 12/04〜12/10 ↔ 前14日 11/20〜12/03・ぶれは±2σ）')
def ctr(v, ad, ds):
    imp = sum(v[(ad, d)][1] for d in ds); clk = sum(v[(ad, d)][2] for d in ds); return imp, clk
for k in sorted(active):
    v = R[k]; ads = sorted({ad for ad, d in v})
    sp = {ad: sum(v[(ad, d)][0] for d in R3) for ad in ads}; tot = sum(sp.values())
    top = max(sp, key=sp.get); share = sp[top] / tot if tot else 0
    line = f'  {k[1]}: 直近3日の取り分 ' + '・'.join(f'{ad} {sp[ad]/tot:.0%}' for ad in ads if sp[ad]) + ' → '
    if share < 0.8: print(line + '8割未満（2本以上に配信が分かれている）＝対象外'); continue
    res = []
    for lab, a_, b_, th in (('急な落ち込み', R3, P7, 0.15), ('ゆっくり', R7, P14, 0.10)):
        i1, c1 = ctr(v, top, a_); i0, c0 = ctr(v, top, b_)
        if not i0 or c0 < 30 or not c1: res.append(f'{lab}: 前の期間が短い'); continue
        r1, r0 = c1 / i1, c0 / i0; ch = r1 / r0 - 1; band = 2 * math.sqrt(1 / c1 + 1 / c0)
        hit = ch <= -th and ch < -band
        res.append(f"{lab} {r1:.2%}（{c1}）←{r0:.2%}（{c0}）{ch:+.0%}・ぶれ±{band:.0%}{' ★当たる' if hit else ''}")
    print(line + f'{top} の: ' + ' ／ '.join(res))

# ---- 広告B（足した広告）の取り分とクリック率: 足した日〜11/16。購入（Meta 計上）は 11/15・11/16 だけ ----
PU = collections.defaultdict(int)
for f, keep in (('scripts/daily/o1116/ad_purchase_1115_1116.txt', ('2026-11-15',)), ('scripts/daily/o1117/ad_purchase_1116_1117.txt', ('2026-11-16',)), ('scripts/daily/o1118/ad_purchase_1117_1118.txt', ('2026-11-17',)), ('scripts/daily/o1119/ad_purchase_1118_1119.txt', ('2026-11-18',)), ('scripts/daily/o1120/ad_purchase_1119_1120.txt', ('2026-11-19',)), ('scripts/daily/o1121/ad_purchase_1120_1121.txt', ('2026-11-20',)), ('scripts/daily/o1122/ad_purchase_1121_1122.txt', ('2026-11-21',)), ('scripts/daily/o1123/ad_purchase_1122_1123.txt', ('2026-11-22',)), ('scripts/daily/o1124/ad_purchase_1123_1124.txt', ('2026-11-23',)), ('scripts/daily/o1125/ad_purchase_1124_1125.txt', ('2026-11-24',)), ('scripts/daily/o1126/ad_purchase_1125_1126.txt', ('2026-11-25',)), ('scripts/daily/o1127/ad_purchase_1126_1127.txt', ('2026-11-26',)), ('scripts/daily/o1128/ad_purchase_1127_1128.txt', ('2026-11-27',)), ('scripts/daily/o1129/ad_purchase_1128_1129.txt', ('2026-11-28',)), ('scripts/daily/o1130/ad_purchase_1129_1130.txt', ('2026-11-29',)), ('scripts/daily/o1201/ad_purchase_1130_1201.txt', ('2026-11-30',)), ('scripts/daily/o1202/ad_purchase_1201_1202.txt', ('2026-12-01',)), ('scripts/daily/o1203/ad_purchase_1202_1203.txt', ('2026-12-02',)), ('scripts/daily/o1204/ad_purchase_1203_1204.txt', ('2026-12-03',)), ('scripts/daily/o1205/ad_purchase_1204_1205.txt', ('2026-12-04',)), ('scripts/daily/o1206/ad_purchase_1205_1206.txt', ('2026-12-05',)), ('scripts/daily/o1207/ad_purchase_1206_1207.txt', ('2026-12-06',)), ('scripts/daily/o1208/ad_purchase_1207_1208.txt', ('2026-12-07',)), ('scripts/daily/o1209/ad_purchase_1208_1209.txt', ('2026-12-08',)), ('scripts/daily/o1210/ad_purchase_1209_1210.txt', ('2026-12-09', '2026-12-10'))):
    for l in open(f):
        if l[0] == '#': continue
        p = l.strip().split(',')
        if p[0] in keep: PU[(p[1], p[2], p[3], p[0])] += int(p[7])
print('\n広告B の結果（足した日以降・広告別 取り分／クリック率）。購入は Meta 計上で 11/15〜12/10 だけ')
for k, since in [(('マグネットドアクッション','マグネットドアクッション'),'2026-11-13'),
                 (('伸縮ガラスクリーナー','伸縮ガラスクリーナー'),'2026-11-14'), (('ワイド水切りワイパー','ワイド水切りワイパー'),'2026-11-14'),
                 (('スマートノーズEMS美顔器v2','スマートノーズEMS美顔器v2'),'2026-11-15'), (('クリアビューレインガードフィルムv2','クリアビューレインガードフィルムv2'),'2026-12-02')]:
    v = R[k]; ds = days('2026-12-04', '2026-12-10'); ALLDS = days(since, '2026-12-10')
    for d in ds + ['計']:
        dd = ALLDS if d == '計' else [d]
        ads = sorted({ad for ad, x in v if x in dd})
        sp = {ad: sum(v[(ad, x)][0] for x in dd) for ad in ads}; tot = sum(sp.values()) or 1
        pu = lambda ad: sum(PU[(k[0], k[1], ad, x)] for x in dd if x >= '2026-11-15')
        print(f'  {k[1]} {d}: ' + '・'.join(f"{ad} {sp[ad]:,}円({sp[ad]/tot:.0%}) CTR {sum(v[(ad,x)][2] for x in dd)/max(1,sum(v[(ad,x)][1] for x in dd)):.2%}（{sum(v[(ad,x)][2] for x in dd)}/{sum(v[(ad,x)][1] for x in dd):,}）購入{pu(ad)}" for ad in ads))
