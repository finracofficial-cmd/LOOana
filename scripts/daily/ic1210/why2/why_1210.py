# 12/10 12時台 ユーザー「ナノガラスとクリーナーなんでわるくなったん？」
# 入力: shop_lp_1119_1210_raw.json（Shopify・商品ページから入った来訪の段ごと・日別）・meta_age_1124_1210_raw.json（Meta・年代別）
import json, math, collections
S = json.load(open('shop_lp_1119_1210_raw.json')); M = json.load(open('meta_age_1124_1210_raw.json'))['rows']
def binle(k, n, p): return sum(math.comb(n, i) * p**i * (1-p)**(n-i) for i in range(k+1))
def rows(key): return [(r['day'], int(r['sessions']), int(r['sessions_with_cart_additions']), int(r['sessions_that_reached_checkout']), int(r['sessions_that_completed_checkout'])) for r in S[key]['tableData']['rows']]
def agg(rs, a, b): x = [r for r in rs if a <= r[0] <= b]; return [sum(r[i] for r in x) for i in range(1, 5)]
for key, nm in (('g', '伸縮ガラスクリーナー'), ('n', 'ナノガラス脱毛パッド')):
    rs = rows(key)
    print(f'■ {nm}（商品ページから入った来訪）日ごと: 来訪・カート率・決済画面からの完了')
    print('  ' + '・'.join(f"{d[5:]} {s}・{c/s:.1%}・{dn}/{ck}" for d, s, c, ck, dn in rs))
    base = agg(rs, '2026-11-19', '2026-12-07'); bad = agg(rs, '2026-12-08', '2026-12-09'); td = agg(rs, '2026-12-10', '2026-12-10')
    pc = base[1] / base[0]; pd = base[3] / base[2]; pb = base[3] / base[0]
    print(f"  11/19〜12/07（19日）: 来訪 {base[0]:,}・カート率 {pc:.2%}・決済画面からの完了 {pd:.1%}・来訪あたり購入 {pb:.2%}")
    print(f"  12/08〜09: 来訪 {bad[0]}・カート {bad[1]}（{bad[1]/bad[0]:.2%}・この割合以下 {binle(bad[1], bad[0], pc):.2%}）・決済画面 {bad[2]}・購入 {bad[3]}（完了 {bad[3]/bad[2]:.0%}・{bad[3]}以下 {binle(bad[3], bad[2], pd):.1%}）・来訪あたり購入 {bad[3]/bad[0]:.2%}（{bad[3]}以下 {binle(bad[3], bad[0], pb):.2%}）")
    print(f"  12/10（12:3x まで）: 来訪 {td[0]}・カート {td[1]}（{td[1]/max(1,td[0]):.1%}）・決済画面 {td[2]}・購入 {td[3]}")
    # 日ごとのカート率のばらつき（19日）
    xs = [c/s for d, s, c, ck, dn in rs if '2026-11-19' <= d <= '2026-12-07']
    print(f"  19日のカート率の幅: {min(xs):.1%}〜{max(xs):.1%}（3.9% 前後の日もある）")
    if key == 'g':
        for k2, lab in (('gs7', '12/01〜07'), ('gs', '12/08〜10')):
            print('  入口別 ' + lab + ': ' + '・'.join(f"{r['referrer_source']} 来訪 {r['sessions']}・カート {r['sessions_with_cart_additions']}（{int(r['sessions_with_cart_additions'])/int(r['sessions']):.1%}）・購入 {r['sessions_that_completed_checkout']}" for r in S[k2]['tableData']['rows'] if int(r['sessions']) >= 5))
# Meta 年代別
print('■ Meta 年代別（広告費の割合・クリック・カート〔Meta〕・購入〔Meta〕）')
Y = ('18-24', '25-34', '35-44', '45-54', '55-64', '65+')
for camp in ('ナノガラス脱毛パッド', '伸縮ガラスクリーナー'):
    for lab, a, b in (('11/24〜12/07', '2026-11-24', '2026-12-07'), ('12/08〜09', '2026-12-08', '2026-12-09')):
        t = collections.defaultdict(lambda: [0, 0, 0, 0])
        for d, c, ag, cost, im, cl, at, pu in M:
            if c == camp and a <= d <= b and ag in Y: x = t[ag]; x[0] += cost; x[1] += cl; x[2] += at; x[3] += pu
        tc = sum(v[0] for v in t.values()); tcl = sum(v[1] for v in t.values()); tat = sum(v[2] for v in t.values()); tpu = sum(v[3] for v in t.values())
        days = (int(b[-2:]) - int(a[-2:]) + 1) if a[5:7] == b[5:7] else 14
        y = sum(t[g][0] for g in Y[:2]) / tc
        print(f"  {camp} {lab}: 広告費/日 {tc/days:,.0f}・18〜34歳の割合 {y:.0%}・クリック {tcl}・カート÷クリック {tat/tcl:.1%}・購入÷クリック {tpu/tcl:.2%}")
        print('    ' + '・'.join(f"{g} 広告費 {t[g][0]/tc:.0%}・カート÷クリック {t[g][2]/max(1,t[g][1]):.1%}・購入÷クリック {t[g][3]/max(1,t[g][1]):.1%}" for g in Y))
