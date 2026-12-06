# -*- coding: utf-8 -*-
"""12/06 12時台 ユーザー「もっと長期でみて分析してみて。」（新CR を作る必要のある、いま走っている広告はどれか・選ばなかった理由）
3週間の比べ方（cr_need_1206）ではなく、広告を出した月からの流れで見る。
入力（どれも Meta・Supermetrics FA の取得そのまま。数字は手で写していない）:
  month_ad_video_0510_1205_raw.json … 月×広告（広告費・表示・クリック・3秒まで見た・最後まで・LPV・購入）
  month_agegender_glass_wfix_4in1_raw.json … 月×キャンペーン×年代×性別
  month_reach_camp_raw.json・life_reach_camp_0510_1205_raw.json … 届いた人数（重複なし）
  ad_daily_4in1_insole_0811_1205_raw.json・ic1202/slowctr・ic1202/glass の日×広告・o1205/ad_level_1026_1205.txt（12/05 は暫定）
お金（倍率・利益・残る粗利）は data/daily の積み直し（w1205.py）。"""
import json, os, io, contextlib, collections, math, datetime as dt
os.chdir('/home/user/LOOana'); D = 'scripts/daily/ic1206/cr/'
out = []
def P(s=''): print(s); out.append(s)
num = lambda x: 0.0 if x in ('null', '') else float(x)
def rows(f):
    for l in json.load(open(f, encoding='utf-8'))['data']['data'].split('\n')[1:]:
        yield [x.strip().strip('"') for x in l.strip().split(',')]
# ---------- 日×広告（広告費・表示・クリック） ----------
DAY = collections.defaultdict(dict)   # (広告セット, 広告) -> 日 -> [cost, imp, clk]
ID2 = {'6982375685008': ('ナノガラス脱毛パッド２', 'A'), '52550574687012': ('W固定スマホ車載ホルダー', 'A'), '52576417698612': ('W固定スマホ車載ホルダー -sab', 'B'),
       '52565416390412': ('伸縮ガラスクリーナー', 'A'), '52574893796212': ('伸縮ガラスクリーナー sabu', 'A'), '52573510000212': ('4-in-1マルチクリーナー', 'B'),
       '52554797283212': ('快適マジックインソール', 'A'), '52585861144012': ('快適マジックインソール v3', 'A')}
for c in rows('scripts/daily/ic1202/slowctr/nano_ad_daily_0510_1201_raw.json'):
    if c[3] in ID2: DAY[ID2[c[3]]][c[0]] = [num(c[4]), num(c[5]), num(c[6])]
for c in rows('scripts/daily/ic1202/slowctr/wkotei_ad_daily_0801_1201_raw.json'):
    if c[3] in ID2: DAY[ID2[c[3]]][c[0]] = [num(c[4]), num(c[5]), num(c[6])]
for c in rows('scripts/daily/ic1202/glass/ad_daily_0907_1201_raw.json'):
    if c[1] in ID2: DAY[ID2[c[1]]][c[0]] = [num(c[2]), num(c[3]), num(c[4])]
for c in rows(D + 'ad_daily_4in1_insole_0811_1205_raw.json'):
    if c[4] in ID2: DAY[ID2[c[4]]][c[0]] = [num(c[5]), num(c[6]), num(c[7])]
chk = 0
for l in open('scripts/daily/o1205/ad_level_1026_1205.txt', encoding='utf-8'):
    if l[0] == '#': continue
    d, camp, aset, ad, cost, imp, clk = l.strip().split(','); k = (aset, ad); v = [float(cost), float(imp), float(clk)]
    if d in DAY[k] and d <= '2026-11-30': chk = max(chk, abs(DAY[k][d][0] - v[0]) / max(1, v[0]))   # 長いファイルと重なる日は長いファイルを使う（12/01 は長いファイルが暫定だったので、あとの取得で上書き）
    else: DAY[k][d] = v
assert chk <= 0.002, chk   # 2つの取得の広告費の差は 0.2% まで（取得した日の違い。いちばん大きい日で 20円）
span = lambda d0, d1: [(dt.date.fromisoformat(d0) + dt.timedelta(i)).isoformat() for i in range((dt.date.fromisoformat(d1) - dt.date.fromisoformat(d0)).days + 1)]
def S3(k, ds): v = [DAY[k].get(d, [0, 0, 0]) for d in ds]; return [sum(x[i] for x in v) for i in range(3)]
L14 = span('2026-11-22', '2026-12-05'); L28 = span('2026-11-08', '2026-12-05')
# ---------- ① 月×広告 ----------
M = collections.defaultdict(dict)   # ad_id -> 月 -> [cost, imp, clk, v3, thru, lpv, pur]
for c in rows(D + 'month_ad_video_0510_1205_raw.json'): M[c[4]][c[0][5:]] = [num(x) for x in c[5:]]
LONG = [('ナノガラス脱毛パッド２ の広告A（5/10〜）', ['6982375685008']), ('伸縮ガラスクリーナー 主 の広告A（9/7〜）', ['52565416390412']), ('伸縮ガラスクリーナー sabu の広告A（10/9〜）', ['52574893796212']),
        ('W固定スマホ車載ホルダー 主 の広告A（8/1〜）', ['52550574687012']), ('W固定スマホ車載ホルダー -sab の広告B（10月〜）', ['52576417698612']),
        ('快適マジックインソール 広告A（8/11〜・11/16 から v3＝同じ動画）', ['52554797283212', '52585861144012']), ('4-in-1マルチクリーナー の広告B（10/4〜）', ['52573510000212'])]
P('■① 長く走っている広告: 月ごと（Meta）。押す人＝100回見せて押した人数・見せる値段＝1,000回見せる値段・3秒＝3秒まで見た÷表示・見て押す＝クリック÷3秒まで見た・買う人＝Meta 購入÷クリック。12月は 12/1〜5 の5日')
BEST = {}
for nm, ids in LONG:
    P('  ' + nm)
    best = None
    for m in ('05', '06', '07', '08', '09', '10', '11', '12'):
        v = [sum(M[i].get(m, [0] * 7)[j] for i in ids) for j in range(7)]
        if v[1] < 3000: continue
        cost, imp, clk, v3, thru, lpv, pur = v
        P(f"    {int(m):>2}月: 広告費 {cost:>9,.0f}｜押す人 {clk/imp*100:.2f}人｜見せる値段 {cost/imp*1000:>5,.0f}円｜1人呼ぶ値段 {cost/clk:>3.0f}円｜3秒 {v3/imp:.1%}｜見て押す {clk/v3:.1%}｜買う人 {pur/clk:.2%}")
        if m != '12' and cost >= 200000 and (best is None or clk / imp > best[1][2] / best[1][1]): best = (m, v)
    BEST[nm] = best
# ---------- ② いちばん押された月 → 直近14日・28日 ----------
KEYS = {LONG[0][0]: [('ナノガラス脱毛パッド２', 'A')], LONG[1][0]: [('伸縮ガラスクリーナー', 'A')], LONG[2][0]: [('伸縮ガラスクリーナー sabu', 'A')], LONG[3][0]: [('W固定スマホ車載ホルダー', 'A')],
        LONG[4][0]: [('W固定スマホ車載ホルダー -sab', 'B')], LONG[5][0]: [('快適マジックインソール', 'A'), ('快適マジックインソール v3', 'A')], LONG[6][0]: [('4-in-1マルチクリーナー', 'B')]}
P('■② いちばん押された月（広告費 20万円以上の月）→ 直近28日（11/8〜12/5）・直近14日（11/22〜12/5）。1人呼ぶ値段の倍 ＝ 見せる値段の倍 ÷ 押す人の倍')
RAT = {}
for nm, ids in LONG:
    m, b = BEST[nm]; bc, bi, bk = b[0], b[1], b[2]
    line = f"  {nm}: {int(m)}月 押す人 {bk/bi*100:.2f}人・見せる値段 {bc/bi*1000:,.0f}円・呼ぶ値段 {bc/bk:.0f}円"
    for lab, ds in (('直近28日', L28), ('直近14日', L14)):
        t = [sum(S3(k, ds)[j] for k in KEYS[nm]) for j in range(3)]
        r = (t[2] / t[1]) / (bk / bi); line += f" → {lab} {t[2]/t[1]*100:.2f}人・{t[0]/t[1]*1000:,.0f}円・{t[0]/t[2]:.0f}円（押す人 ×{r:.2f}・見せる値段 ×{(t[0]/t[1])/(bc/bi):.2f}・呼ぶ値段 ×{(t[0]/t[2])/(bc/bk):.2f}）"
        if lab == '直近14日': RAT[nm] = (r, t, (bc, bi, bk), m)
    P(line)
# 動画の見られ方: いちばん押された月 → 11月〜12/5
P('  動画の見られ方（いちばん押された月 → 11月と12/1〜5 の合計）: 3秒まで見た人の割合｜見た人が押す割合')
for nm, ids in LONG:
    m, b = BEST[nm]; v = [sum(M[i].get(mm, [0] * 7)[j] for i in ids for mm in ('11', '12')) for j in range(7)]
    P(f"    {nm}: 3秒 {b[3]/b[1]:.1%} → {v[3]/v[1]:.1%}（×{(v[3]/v[1])/(b[3]/b[1]):.2f}）｜見て押す {b[2]/b[3]:.1%} → {v[2]/v[3]:.1%}（×{(v[2]/v[3])/(b[2]/b[3]):.2f}）｜買う人 {b[6]/b[2]:.2%} → {v[6]/v[2]:.2%}")
# ---------- ③ 顔ぶれの分 ↔ 同じ層の中 ----------
AG = collections.defaultdict(lambda: collections.defaultdict(dict))
for c in rows(D + 'month_agegender_glass_wfix_4in1_raw.json'):
    if c[2] == 'Unknown' or c[3] == 'unknown': continue
    AG[c[1]][c[0][5:]][(c[2], c[3])] = [num(c[4]), num(c[5]), num(c[6])]
def mixwithin(camp, m0, m1):
    a, b = AG[camp][m0], AG[camp][m1]; segs = [s for s in a if s in b and a[s][1] >= 300 and b[s][1] >= 300]
    i0 = sum(a[s][1] for s in segs); i1 = sum(b[s][1] for s in segs)
    c0 = sum(a[s][2] for s in segs) / i0; c1 = sum(b[s][2] for s in segs) / i1
    cx = sum(b[s][1] / i1 * a[s][2] / a[s][1] for s in segs)   # 新しい顔ぶれ × 前の押す人
    return c0, c1, cx / c0, c1 / cx, sum(a[s][1] for s in segs if s[1] == 'male') / i0, sum(b[s][1] for s in segs if s[1] == 'male') / i1, a, b
P('■③ 押す人の変化を「見ている人の顔ぶれが変わった分」と「同じ年代×性別の中で減った分」に分ける（キャンペーン全体・12区分）')
for camp, m0, m1 in (('伸縮ガラスクリーナー', '09', '11'), ('W固定スマホ車載ホルダー', '09', '11'), ('W固定スマホ車載ホルダー', '08', '11'), ('4-in-1マルチクリーナー', '10', '11')):
    c0, c1, mix, within, ml0, ml1, a, b = mixwithin(camp, m0, m1)
    P(f"  {camp} {int(m0)}月 → {int(m1)}月: 押す人 {c0*100:.2f} → {c1*100:.2f}人（×{c1/c0:.2f}）＝ 顔ぶれの分 ×{mix:.2f} × 同じ層の中 ×{within:.2f}｜男性の割合 {ml0:.0%} → {ml1:.0%}")
    if (camp, m0) in (('伸縮ガラスクリーナー', '09'), ('W固定スマホ車載ホルダー', '09')):
        big = sorted([s for s in a if s in b], key=lambda s: -b[s][1])[:5]
        P('      表示の多い5つの層: ' + '・'.join(f"{ {'male':'男性','female':'女性'}[s[1]]}{s[0]} {a[s][2]/a[s][1]*100:.2f} → {b[s][2]/b[s][1]*100:.2f}人（×{(b[s][2]/b[s][1])/(a[s][2]/a[s][1]):.2f}）" for s in big))
P('  ナノガラス脱毛パッド 5月 → 11月（12/04 の計算・ic1204/nano）: ×0.43 ＝ 顔ぶれの分 ×0.79 × 同じ層の中 ×0.54')
AGA = collections.defaultdict(lambda: collections.defaultdict(dict))   # 広告1本ずつ（主の広告A）
for c in rows(D + 'month_ad_agegender_glassA_wfixA_raw.json'):
    if c[2] == 'Unknown' or c[3] == 'unknown': continue
    AGA[c[1]][c[0][5:]][(c[2], c[3])] = [num(c[4]), num(c[5]), num(c[6])]
def mw(tab, m0, m1s):
    a = tab[m0]; b = {}
    for m in m1s:
        for s_, v in tab[m].items(): x = b.setdefault(s_, [0, 0, 0]); x[0] += v[0]; x[1] += v[1]; x[2] += v[2]
    segs = [s_ for s_ in a if s_ in b and a[s_][1] >= 300 and b[s_][1] >= 300]; i0 = sum(a[s_][1] for s_ in segs); i1 = sum(b[s_][1] for s_ in segs)
    c0 = sum(a[s_][2] for s_ in segs) / i0; c1 = sum(b[s_][2] for s_ in segs) / i1; cx = sum(b[s_][1] / i1 * a[s_][2] / a[s_][1] for s_ in segs)
    p0 = sum(a[s_][0] for s_ in segs) / i0; p1 = sum(b[s_][0] for s_ in segs) / i1; px = sum(b[s_][1] / i1 * a[s_][0] / a[s_][1] for s_ in segs)
    return c0, c1, cx / c0, c1 / cx, sum(a[s_][1] for s_ in segs if s_[1] == 'male') / i0, sum(b[s_][1] for s_ in segs if s_[1] == 'male') / i1, px / p0, p1 / px, a, b, segs
P('  広告1本ずつ（主の広告A だけ・月×年代×性別）: 押す人と見せる値段を「顔ぶれの分 × 同じ層の中」に分ける')
for nm, aid, m0, m1s, lab in (('伸縮ガラスクリーナー 主 の広告A', '52565416390412', '09', ('11', '12'), '9月 → 11月〜12/5'), ('伸縮ガラスクリーナー 主 の広告A', '52565416390412', '09', ('10',), '9月 → 10月'),
                              ('W固定スマホ車載ホルダー 主 の広告A', '52550574687012', '09', ('11', '12'), '9月 → 11月〜12/5'), ('W固定スマホ車載ホルダー 主 の広告A', '52550574687012', '08', ('09',), '8月 → 9月'), ('W固定スマホ車載ホルダー 主 の広告A', '52550574687012', '08', ('11', '12'), '8月 → 11月〜12/5')):
    c0, c1, mix, within, ml0, ml1, pmix, pwithin, a_, b_, segs = mw(AGA[aid], m0, m1s)
    P(f"    {nm} {lab}: 押す人 {c0*100:.2f} → {c1*100:.2f}人（×{c1/c0:.2f}）＝ 顔ぶれ ×{mix:.2f} × 同じ層の中 ×{within:.2f}｜見せる値段 ×{pmix*pwithin:.2f} ＝ 顔ぶれ ×{pmix:.2f} × 同じ層の中 ×{pwithin:.2f}｜男性 {ml0:.0%} → {ml1:.0%}・45歳以上 {sum(a_[s_][1] for s_ in segs if s_[0] in ('45-54','55-64','65+'))/sum(a_[s_][1] for s_ in segs):.0%} → {sum(b_[s_][1] for s_ in segs if s_[0] in ('45-54','55-64','65+'))/sum(b_[s_][1] for s_ in segs):.0%}")
    if lab == '9月 → 11月〜12/5':
        big = sorted(segs, key=lambda s_: -b_[s_][1])[:5]
        P('        表示の多い5つの層: ' + '・'.join(f"{ {'male':'男性','female':'女性'}[s_[1]]}{s_[0]} {a_[s_][2]/a_[s_][1]*100:.2f} → {b_[s_][2]/b_[s_][1]*100:.2f}人" for s_ in big))
# ---------- ④ 届いた人数 ----------
P('■④ 届いた人数（重複なし）と1人あたりの回数（5/10〜12/5 の通算・キャンペーン）｜月ごとの人数の合計 ÷ 通算の人数（1より大きいほど、月をまたいで同じ人に出ている）')
LIFE = {c[0]: [num(x) for x in c[1:]] for c in rows(D + 'life_reach_camp_0510_1205_raw.json')}
MR = collections.defaultdict(dict)
for c in rows(D + 'month_reach_camp_raw.json'): MR[c[1]][c[0][5:]] = [num(x) for x in c[2:]]
for camp in ('ナノガラス脱毛パッド', '伸縮ガラスクリーナー', '快適マジックインソール', 'W固定スマホ車載ホルダー', '4-in-1マルチクリーナー'):
    r, f = LIFE[camp][0], LIFE[camp][1]; sm = sum(v[0] for v in MR[camp].values())
    P(f"  {camp}: {r/1e4:,.0f}万人・1人あたり {f:.2f}回｜月ごとの合計 {sm/1e4:,.0f}万人（÷通算 {sm/r:.2f}）｜月ごとの人数: " + '・'.join(f"{int(m)}月 {v[0]/1e4:.0f}万" for m, v in sorted(MR[camp].items())))
# ---------- ⑤ お金（商品ごと・月ごと） ----------
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open('scripts/daily/w1205.py', encoding='utf-8').read(), g)
SS, ALLD, A, WIN, qty = g['S'], g['ALLD'], g['A'], g['WIN'], g['qty']
CL = collections.defaultdict(lambda: collections.defaultdict(float))   # キャンペーン -> 日 -> クリック
for l in json.load(open('scripts/daily/ic1201/cpmsale/meta_camp_daily_0201_1130_raw.json', encoding='utf-8'))['data']['data'].split('\n')[1:]:
    head, c, i, k = l.strip().rsplit(',', 3); d, camp = head.split(',', 1); CL[camp.strip('"')][d] = num(k)
for l in open('scripts/daily/o1205/ad_level_1026_1205.txt', encoding='utf-8'):
    if l[0] == '#': continue
    d, camp, aset, ad, cost, imp, clk = l.strip().split(',')
    if d >= '2026-12-01': CL[camp][d] += float(clk)
PC = {'ナノガラス脱毛パッド': ['ナノガラス脱毛パッド'], '伸縮ガラスクリーナー': ['伸縮ガラスクリーナー'], 'W固定スマホ車載ホルダー': ['W固定スマホ車載ホルダー'],
      '快適マジックインソール': ['快適マジックインソール', '快適マジックインソールv2', '快適マジックインソール v3'], '4-in-1マルチクリーナー': ['4-in-1マルチクリーナー']}
def money(n, ds):
    ds = [d for d in ds if d in ALLD]; k = 'L' + ds[0] + ds[-1]; WIN[k] = ds
    sal = sum(SS[n][d][0] - SS[n][d][1] for d in ds if d in SS[n]); q, cst = qty(n, ds, k); a = A(ds, n); c = sum(CL[cp].get(d, 0) for cp in PC[n] for d in ds)
    return dict(n=len(ds), sal=sal, gp=sal - cst, a=a, c=c)
P('■⑤ 商品ごとのお金: 月ごと（Shopify の売上・原価 × Meta の広告費とクリック）。広告費/日｜倍率｜利益/日｜1人呼ぶ値段 ↔ 来た1人から残る粗利')
NOW = {}
for n, start in (('ナノガラス脱毛パッド', '2026-07-17'), ('伸縮ガラスクリーナー', '2026-09-07'), ('W固定スマホ車載ホルダー', '2026-08-01'), ('快適マジックインソール', '2026-08-11'), ('4-in-1マルチクリーナー', '2026-10-04')):
    P('  ' + n)
    wins = [(f"{int(m)}月", [d for d in ALLD if d[5:7] == m and d >= start]) for m in ('07', '08', '09', '10', '11')] + [('直近28日', L28), ('直近14日', L14)]
    for lab, ds in wins:
        if len(ds) < 5: continue
        try: t = money(n, ds)
        except AssertionError as e: P(f'    {lab}: 計算できず（期間の中で売価が変わっている）'); continue
        if t['a'] < 30000: continue
        P(f"    {lab}（{t['n']}日）: 広告費 {t['a']/t['n']:>7,.0f}/日｜倍率 {t['gp']/t['a']:.2f}｜利益 {(t['gp']-t['a'])/t['n']:>+8,.0f}/日｜呼ぶ値段 {t['a']/t['c']:.0f}円 ↔ 残る粗利 {t['gp']/t['c']:.0f}円")
        if lab == '直近14日': NOW[n] = t
# ---------- ⑥ 出して5週以内の広告: 出してからの週ごと ----------
P('■⑥ 11月以降に出した広告: 出してからの週ごと（Meta）。押す人｜見せる値段｜1人呼ぶ値段')
for k, lab in ((('ワイド水切りワイパー', 'A'), 'ワイド水切りワイパー の広告A（11/4〜）'), (('ワイド水切りワイパー', 'B'), 'ワイド水切りワイパー の広告B（11/14〜）'), (('スマートノーズEMS美顔器v2', 'B'), 'スマートノーズEMS美顔器 v2 の広告B（11/14〜）'),
               (('360°マルチクリップ車載スマホホルダー', 'B'), '360°マルチクリップ車載スマホホルダー の広告B（11/16〜）'), (('クリアビューレインガードフィルムv2', 'B'), 'クリアビューレインガードフィルム v2 の広告B（11/23〜）'),
               (('2WAY防眩サンバイザー', 'A'), '2WAY防眩サンバイザー の広告A（11/27〜）'), (('ナノガラス爪やすり', 'A'), 'ナノガラス爪やすり の広告A（11/29〜）'), (('ワイパーリフレッシュツール', 'A'), 'ワイパーリフレッシュツール の広告A（12/2〜）')):
    ds = sorted(d for d, v in DAY[k].items() if v[1] >= 200)
    if not ds: continue
    d0 = dt.date.fromisoformat(ds[0]); parts = []; first = None
    for w in range(6):
        wd = [(d0 + dt.timedelta(w * 7 + i)).isoformat() for i in range(7)]; wd = [d for d in wd if d <= '2026-12-05']
        if not wd: break
        t = S3(k, wd)
        if t[2] < 20: continue
        if first is None: first = t
        parts.append(f"{w+1}週目（{len(wd)}日）{t[2]/t[1]*100:.2f}人・{t[0]/t[1]*1000:,.0f}円・{t[0]/t[2]:.0f}円")
    last = S3(k, [d for d in span('2026-11-29', '2026-12-05')])
    tail = ''
    if first and last[2] >= 20 and first is not None:
        r = (last[2] / last[1]) / (first[2] / first[1]); b = 2 * math.sqrt(1 / first[2] + 1 / last[2])
        tail = f"｜直近7日 ÷ 1週目: 押す人 ×{r:.2f}（ぶれ ±{b:.0%}）・見せる値段 ×{(last[0]/last[1])/(first[0]/first[1]):.2f}・呼ぶ値段 ×{(last[0]/last[2])/(first[0]/first[2]):.2f}"
    P(f"  {lab}: " + ' → '.join(parts) + tail)
# カタログ全部（テスト）: 月ごと（キャンペーン）
CM = collections.defaultdict(lambda: [0, 0, 0])
for l in json.load(open('scripts/daily/ic1201/cpmsale/meta_camp_daily_0201_1130_raw.json', encoding='utf-8'))['data']['data'].split('\n')[1:]:
    head, c, i, k = l.strip().rsplit(',', 3); d, camp = head.split(',', 1)
    if camp.strip('"') == 'カタログ全部（テスト）': x = CM[d[5:7]]; x[0] += num(c); x[1] += num(i); x[2] += num(k)
P('  カタログ全部（テスト）（4/22〜・動画の広告ではない）月ごと: ' + '・'.join(f"{int(m)}月 {v[2]/v[1]*100:.2f}人・{v[0]/v[2]:.0f}円" for m, v in sorted(CM.items()) if v[1] > 5000))
# ---------- ⑦ 大きさ（計算） ----------
P('■⑦ 大きさの目安（計算・予測ではない）: 押す人が今より2割増えたら、同じ予算で来る人が2割増える。来た人の買い方が同じなら 利益の増え方 ＝ いまの日予算 × 直近14日の倍率 × 0.2')
BUD = {'ナノガラス脱毛パッド': 21000, '伸縮ガラスクリーナー': 24000, 'W固定スマホ車載ホルダー': 14000, '快適マジックインソール': 12000, '4-in-1マルチクリーナー': 15000}
SETB = {LONG[0][0]: 21000, LONG[1][0]: 12000, LONG[2][0]: 12000, LONG[3][0]: 7000, LONG[4][0]: 7000, LONG[5][0]: 12000, LONG[6][0]: 15000}   # 広告セットの日予算（12/06 00:2x の直読）
PROD = {LONG[0][0]: 'ナノガラス脱毛パッド', LONG[1][0]: '伸縮ガラスクリーナー', LONG[2][0]: '伸縮ガラスクリーナー', LONG[3][0]: 'W固定スマホ車載ホルダー', LONG[4][0]: 'W固定スマホ車載ホルダー', LONG[5][0]: '快適マジックインソール', LONG[6][0]: '4-in-1マルチクリーナー'}
for nm, ids in LONG:
    t = NOW[PROD[nm]]; m = t['gp'] / t['a']; b = SETB[nm]; room = 1 / RAT[nm][0]
    P(f"  {nm}: 広告セットの日予算 {b:,}・商品の直近14日の倍率 {m:.2f} → 押す人が2割増えるごとに +{b*m*0.2:,.0f}円/日｜いちばん押された月（{int(RAT[nm][3])}月）まで戻ると 押す人 ×{room:.2f}" + (f"（計算上 +{b*m*(room-1):,.0f}円/日）" if room > 1.05 else '（もう戻る余地はほぼ無い）'))
# ワイド水切りワイパー・クリアビューレインガードフィルム: 取り分と、同じ動画の前のキャンペーン
P('■⑧ 補足')
for w0 in ('2026-11-15', '2026-11-22', '2026-11-29'):
    ds = span(w0, (dt.date.fromisoformat(w0) + dt.timedelta(6)).isoformat()); a_ = S3(('ワイド水切りワイパー', 'A'), ds); b_ = S3(('ワイド水切りワイパー', 'B'), ds)
    P(f"  ワイド水切りワイパー {w0[5:]}〜の7日: 広告A 取り分 {a_[0]/(a_[0]+b_[0]):.0%}・{a_[2]/a_[1]*100:.2f}人・{a_[0]/a_[2]:.0f}円｜広告B {b_[2]/b_[1]*100:.2f}人・{b_[0]/b_[2]:.0f}円")
v1 = S3(('クリアビューレインガードフィルム', 'A'), span('2026-11-05', '2026-11-12')); v2a = S3(('クリアビューレインガードフィルムv2', 'B'), span('2026-11-23', '2026-11-29')); v2b = S3(('クリアビューレインガードフィルムv2', 'B'), span('2026-11-30', '2026-12-05'))
P(f"  クリアビューレインガードフィルム（同じ動画）: 最初のキャンペーン 11/5〜12 {v1[2]/v1[1]*100:.2f}人・{v1[0]/v1[1]*1000:,.0f}円・{v1[0]/v1[2]:.0f}円 → v2 の1週目 {v2a[2]/v2a[1]*100:.2f}人・{v2a[0]/v2a[1]*1000:,.0f}円・{v2a[0]/v2a[2]:.0f}円 → 2週目（6日）{v2b[2]/v2b[1]*100:.2f}人・{v2b[0]/v2b[1]*1000:,.0f}円・{v2b[0]/v2b[2]:.0f}円")
open(D + 'cr_long_1206.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
