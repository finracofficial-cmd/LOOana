# -*- coding: utf-8 -*-
"""12/11 ユーザー「期間最大にした場合のフリークエンシーもみれば磨耗かわからない？」
入力: reach_cum_0401_<月末>_raw.json（4/1 からその日までの累計。到達人数は広告セットの中で重複なし）
月ごとに: 表示・クリック・クリック率（累計の差）／新しく届いた人（累計の到達の差）／1,000回見せたうち新しく届いた人／その時点の累計の1人あたり回数（累計表示 ÷ 累計到達）"""
import json, os, math, collections
D = os.path.dirname(os.path.abspath(__file__)) + '/'
ENDS = ['0531', '0630', '0731', '0831', '0930', '1031', '1130', '1210']
LAB = {'0531': '4〜5月', '0630': '6月', '0731': '7月', '0831': '8月', '0930': '9月', '1031': '10月', '1130': '11月', '1210': '12/1〜10'}
CUM = {}
for e in ENDS:
    d = json.load(open(D + f'reach_cum_0401_{e}_raw.json', encoding='utf-8'))['result']['data']['data']
    rows = d.split('\n')[1:]
    x = {}
    for r in rows:
        c = r.strip().rsplit(',', 4)
        k = c[0]; reach, imp, clk, cost = [int(v) if v not in ('null', '') else 0 for v in c[1:]]
        x[k] = dict(reach=reach, imp=imp, clk=clk, cost=cost)
    CUM[e] = x
NAME = {'ナノガラス脱毛パッド,ナノガラス脱毛パッド２': 'ナノガラス脱毛パッド２', '伸縮ガラスクリーナー,伸縮ガラスクリーナー': '伸縮ガラスクリーナー（主）',
        '伸縮ガラスクリーナー,伸縮ガラスクリーナー sabu': '伸縮ガラスクリーナー sabu', 'W固定スマホ車載ホルダー,W固定スマホ車載ホルダー': 'W固定スマホ車載ホルダー（主）',
        'W固定スマホ車載ホルダー,W固定スマホ車載ホルダー -sab': 'W固定スマホ車載ホルダー -sab', '4-in-1マルチクリーナー,4-in-1マルチクリーナー': '4-in-1マルチクリーナー',
        'カタログ全部（テスト）,カタログ全部（テスト）': 'カタログ全部（テスト）', '快適マジックインソール,快適マジックインソール': '快適マジックインソール（旧）',
        '形状記憶日傘,形状記憶日傘': '形状記憶日傘', '害虫ブロッカー,害虫ブロッカー': '害虫ブロッカー', '4WAY 取り付けOK 小型瞬間冷却ハンディファン,4WAY 取り付けOK 小型瞬間冷却ハンディファン': '4WAY 取り付けOK 小型瞬間冷却ハンディファン',
        '完全遮光・形状記憶・晴雨兼用・UV日傘,完全遮光・形状記憶・晴雨兼用・UV日傘': '完全遮光・形状記憶・晴雨兼用・UV日傘', '接触冷感UVパーカー,接触冷感UVパーカー': '接触冷感UVパーカー',
        '姿勢サポートチェア,姿勢サポートチェア': '姿勢サポートチェア', 'バランスケアスリッパ,バランスケアスリッパ v2': 'バランスケアスリッパ v2', '偏光・調光サングラス,偏光・調光サングラス': '偏光・調光サングラス',
        'ムダ毛シェーバー,ムダ毛シェーバー': 'ムダ毛シェーバー', 'ナノガラス脱毛パッド,ナノガラス脱毛パッド３（BC検証用）': 'ナノガラス脱毛パッド３（BC検証用）',
        'ワイド水切りワイパー,ワイド水切りワイパー': 'ワイド水切りワイパー', 'スマートノーズEMS美顔器v2,スマートノーズEMS美顔器v2': 'スマートノーズEMS美顔器 v2',
        '360°マルチクリップ車載スマホホルダー,360°マルチクリップ車載スマホホルダー': '360°マルチクリップ車載スマホホルダー', 'マグネットドアクッション,マグネットドアクッション': 'マグネットドアクッション',
        '伸縮ワックス洗車ブラシ,伸縮ワックス洗車ブラシ': '伸縮ワックス洗車ブラシ', '健康サンダル,足裏ツボ ｖ２': '健康サンダル（足裏ツボ ｖ２）', 'UV歯ブラシ除菌器,UV歯ブラシ除菌器 A０９１８': 'UV歯ブラシ除菌器 A０９１８',
        '携帯電動シェーバー,携帯電動シェーバー': '携帯電動シェーバー', '高見えレザーヘッドレストフック,高見えレザーヘッドレストフック': '高見えレザーヘッドレストフック'}
L = []; P = L.append
P('■ 広告セットごと・月ごと（4/1 からの累計の差で出した。到達人数は広告セットの中で重複なし）')
P('  月｜広告費｜表示｜クリック率｜新しく届いた人｜1,000回見せたうち新しく届いた人｜その月末の累計 1人あたり回数')
SUM = []
for k, nm in NAME.items():
    seq = []; prev = dict(reach=0, imp=0, clk=0, cost=0)
    for e in ENDS:
        x = CUM[e].get(k)
        if not x: continue
        imp = x['imp'] - prev['imp']; clk = x['clk'] - prev['clk']; cost = x['cost'] - prev['cost']; new = x['reach'] - prev['reach']
        if imp >= 3000:
            seq.append(dict(m=LAB[e], cost=cost, imp=imp, clk=clk, ctr=clk / imp * 100, new=new, npk=new / imp * 1000, cf=x['imp'] / x['reach'], creach=x['reach']))
        prev = x
    if len(seq) < 2: continue
    P(f'  {nm}')
    for s in seq:
        P(f"    {s['m']}｜{s['cost']:,}円｜{s['imp']:,}｜{s['ctr']:.2f}%｜{s['new']:,}｜{s['npk']:.0f}人｜{s['cf']:.2f}回（累計 {s['creach']:,}人）")
    best = max(seq, key=lambda s: s['ctr'] if s['imp'] >= 20000 else 0)
    last = seq[-1]
    SUM.append((nm, best, last))
P('')
P('■ いちばん押された月 → いま（最後の月）: クリック率の比・1,000回見せたうち新しく届いた人・累計の1人あたり回数')
P('  広告セット｜いちばん押された月 クリック率｜いま クリック率（比）｜新しく届いた人/1,000回 そのとき → いま｜累計の1人あたり回数 いま')
xs, ys = [], []
for nm, b, l in sorted(SUM, key=lambda t: t[2]['ctr'] / t[1]['ctr']):
    r = l['ctr'] / b['ctr']
    P(f"  {nm}｜{b['m']} {b['ctr']:.2f}%｜{l['m']} {l['ctr']:.2f}%（×{r:.2f}）｜{b['npk']:.0f} → {l['npk']:.0f}人｜{l['cf']:.2f}回")
    if l['imp'] >= 20000 and b is not l: xs.append(l['cf']); ys.append(math.log(r))
if len(xs) > 3:
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    cov = sum((a - mx) * (b - my) for a, b in zip(xs, ys)); vx = sum((a - mx) ** 2 for a in xs); vy = sum((b - my) ** 2 for b in ys)
    P(f'  累計の1人あたり回数 と クリック率の比（対数）の相関: {cov / math.sqrt(vx * vy):+.2f}（{len(xs)}本・いまの月の表示 2万回以上）')
open(D + 'freq_1211.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L))

# 同じ広告セットの中で: 月ごとの「新しく届いた人/1,000回」とクリック率は一緒に動くか（広告セットごとに平均を引いてから・対数）
pts = []; byset = collections.defaultdict(list)
for k, nm in NAME.items():
    prev = dict(reach=0, imp=0, clk=0)
    for e in ENDS:
        x = CUM[e].get(k)
        if not x: continue
        imp = x['imp'] - prev['imp']; clk = x['clk'] - prev['clk']; new = x['reach'] - prev['reach']
        if imp >= 20000 and clk > 0 and new > 0: byset[nm].append((math.log(new / imp), math.log(clk / imp), x['imp'] / x['reach']))
        prev = x
for nm, v in byset.items():
    if len(v) < 3: continue
    ma = sum(a for a, _, _ in v) / len(v); mb = sum(b for _, b, _ in v) / len(v); mc = sum(c for _, _, c in v) / len(v)
    for a, b, c in v: pts.append((a - ma, b - mb, c - mc))
def corr(u, w):
    mu, mw = sum(u) / len(u), sum(w) / len(w)
    return sum((a - mu) * (b - mw) for a, b in zip(u, w)) / math.sqrt(sum((a - mu) ** 2 for a in u) * sum((b - mw) ** 2 for b in w))
P('')
P(f"■ 同じ広告セットの中（月ごと・広告セットの平均を引いた・{len(pts)}点・{sum(1 for v in byset.values() if len(v) >= 3)}本）")
P(f"  新しく届いた人/1,000回 と クリック率 の相関: {corr([p[0] for p in pts], [p[1] for p in pts]):+.2f}")
P(f"  累計の1人あたり回数 と クリック率 の相関: {corr([p[2] for p in pts], [p[1] for p in pts]):+.2f}")
s = sorted(pts, key=lambda p: p[2])
n = len(s) // 3
lo, hi = s[:n], s[-n:]
P(f"  累計の回数が その広告セットの平均より少ない月 {n}点: クリック率 ×{math.exp(sum(p[1] for p in lo)/n):.2f}／多い月 {n}点: ×{math.exp(sum(p[1] for p in hi)/n):.2f}（広告セットの平均を 1 として）")
open(D + 'freq_1211.txt', 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L[-5:]))
