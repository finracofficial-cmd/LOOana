"""商品としての売れ方を見る（2026-12-25 ユーザー「商品単位で予算をきめて、広告複数ある場合はその段階で個別分析」「カタログ…重複…ちゃんとわかるように」）
使い方: python3 scripts/product_view.py <注文 raw.json> <昨日 YYYY-MM-DD> <カタログの商品ごとの広告費 昨日 raw> <同 7日 raw> [保存先]
注文 raw: graphql の結果（別名 d1＝昨日・d7＝7日）。
  FROM sales SHOW orders, net_items_sold, gross_sales, discounts GROUP BY product_title, product_variant_title, order_utm_campaign, order_utm_content, order_referrer_source SINCE <日> UNTIL <日> ORDER BY gross_sales DESC LIMIT 200／700
カタログ raw: Supermetrics data_query・fields product_id,cost,impressions,link_clicks・filters "adcampaign_name =@ カタログ AND cost > 100"（7日は cost > 100、昨日は cost > 50 でよい。少額の残りは「商品に分けられない分」に出る）
商品の全部の注文を来た道で4つに分ける: 自分の広告／カタログ全部（テスト）／ほかの商品の広告／印なし（広告の印が無い・検索・メール等）。
倍率は2つ: ①商品の倍率 ＝ 全部の注文の粗利 ÷（その商品の広告費 ＋ カタログがその商品に使った額）＝予算の判断はこれ。カタログの注文も広告費も1回ずつ入るので、足すと店の合計になる
           ②自分の広告だけ ＝ 印つきの注文の粗利 ÷ その商品の広告費（同じ商品の広告どうしを比べるときだけ使う）
カタログの額は「その商品を見せた分」。見て別の商品を買った人もいる。個数と粗利は毎朝の集計（/tmp/rep<MMDD>w.pkl）と一致するか確かめる。"""
import csv, json, pickle, re, sys, datetime, io, contextlib
raw, END = sys.argv[1], sys.argv[2]; mmdd = END[5:7] + END[8:]
d = json.load(open(raw)); d = d.get('data', d); pk = pickle.load(open(f'/tmp/rep{mmdd}w.pkl', 'rb'))
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(open(f'scripts/daily/w{mmdd}.py').read(), g)
C2P = {c: p for p, c in g['MAP'].items()}
for p, cs in g['MULTI'].items():
    for c in cs: C2P[c] = p
prod = lambda c: C2P.get(c, c)
short = lambda t: re.sub(r'【[^】]*】', '', t).replace('LOOTY', '').strip()
src = open('scripts/start_here.py', encoding='utf-8').read(); i = src.index('ALIAS = {'); ns = {}; exec(src[i:src.index('\n# 印つきの注文', i)], ns)
AID = {r['ad_id']: r['campaign'] for r in csv.DictReader(open('data/daily/daily_ad_video.csv', encoding='utf-8'))}
AID.update({k: v[0] for k, v in ns['ALIAS'].items()})
CAMP = {}
for r in csv.DictReader(open('data/daily/daily_utm_content.csv', encoding='utf-8')):
    if r['utm_content'] in AID: CAMP[r['utm_campaign']] = AID[r['utm_content']]
CAT = '6966272711008'
def catcost(f):
    t = json.load(open(f))['data']['data']; Z = {}
    for m in re.finditer(r'"\d+, (.*)",([\d.]+),(\d+|null),(\d+|null)\s*$', t, re.M):
        z = Z.setdefault(short(m[1]), [0, 0]); z[0] += float(m[2]); z[1] += int(m[4]) if m[4] != 'null' else 0
    return Z
def agg(rows):
    X = {}
    for r in rows:
        t = r['product_title']
        if not t: continue
        n = short(t)
        if n.startswith('VIP特典') or n == '優先配送': continue
        c, u = r['order_utm_campaign'], r['order_utm_content']
        if c == CAT: k = 'カタログ'
        else:
            cn = AID.get(u) or CAMP.get(c)
            k = '印なし' if not cn else ('自分' if prod(cn) == n else 'ほか')
        x = X.setdefault(n, {}).setdefault(k, [0, 0, 0]); x[0] += int(r['orders']); x[1] += int(r['net_items_sold']); x[2] += int(float(r['gross_sales'])) + int(float(r['discounts']))
    return X
out = []; P = out.append; RES = {}
KS = ('自分', 'カタログ', 'ほか', '印なし'); CN = 'カタログ全部（テスト）'
for tag, rows, N, Q, K, A, cf in ((END, d['d1'], pk['N1'], pk['Q1'], pk['K1'], pk['A1'], sys.argv[3]), ('7日', d['d7'], pk['N7'], pk['Q7'], pk['K7'], pk['A7'], sys.argv[4])):
    assert not rows['parseErrors']; X = agg(rows['tableData']['rows']); Z = catcost(cf); lost = []
    CT = pk['CAT1'] if tag == END else pk['CAT7']; rest = CT - sum(z[0] for z in Z.values())
    names = set(X) | {n for n, a in A.items() if a and n != CN} | set(Z); row = {}
    for n in names:
        x = X.get(n, {}); q = sum(v[1] for v in x.values()); s = sum(v[2] for v in x.values())
        if n in X and (q != Q.get(n, 0) or abs(s - N.get(n, 0)) > 1): lost.append((n, q, Q.get(n), s, N.get(n)))
        u = K.get(n, 0) / Q[n] if Q.get(n) else 0; gp = {k: x[k][2] - u * x[k][1] if k in x else 0 for k in KS}
        row[n] = (x, gp, A.get(n, 0), Z.get(n, [0, 0]), q); RES[(tag, n)] = row[n]
    prof = lambda n: sum(row[n][1].values()) - row[n][2] - row[n][3][0]; f = lambda v, a: f'{v / a:.2f}' if a else '—'
    P(f'■ {tag}・1段目: 広告を出している商品（利益の順）: 商品｜個数〔自分の広告・カタログ・ほかの商品の広告・印なし〕｜広告費（＋カタログの分）｜利益｜商品の倍率｜（参考）自分の広告だけ')
    for n in sorted((n for n in row if row[n][2]), key=lambda n: -prof(n)):
        x, gp, a, z, q = row[n]
        P(f"  {n}｜{q}〔{'・'.join(str(x[k][1]) if k in x else '0' for k in KS)}〕｜{a:,.0f}（＋{z[0]:,.0f}）｜{prof(n):+,.0f}｜{f(sum(gp.values()), a + z[0])}｜{f(gp['自分'], a)}")
    P(f'■ {tag}・3段目: カタログが使った額と取った個数（使った額の順・300円以上）: 商品｜カタログの広告費｜呼んだ人｜個数｜カタログの分の倍率')
    for n in sorted((n for n in row if row[n][3][0] >= 300), key=lambda n: -row[n][3][0]):
        x, gp, a, z, q = row[n]; P(f"  {'' if a else '（広告なし）'}{n}｜{z[0]:,.0f}｜{z[1]}｜{x['カタログ'][1] if 'カタログ' in x else 0}｜{f(gp['カタログ'], z[0])}")
    on = [n for n in row if row[n][2]]; off = [n for n in row if not row[n][2]]
    for nm, L in (('広告を出している商品', on), ('広告を止めた商品', off)):
        c = sum(row[n][3][0] for n in L); g_ = sum(row[n][1]['カタログ'] for n in L)
        P(f"  計 {nm}: カタログの広告費 {c:,.0f}・{sum(row[n][0].get('カタログ', [0, 0])[1] for n in L)}個・倍率 {f(g_, c)}")
    P(f'  商品に分けられない分（少額の行など）{rest:,.0f} ／ カタログの広告費の合計 {CT:,.0f}')
    P(f"  検算: 商品の利益の合計 {sum(prof(n) for n in row):+,.0f} − 分けられない分 {rest:,.0f} ＝ {sum(prof(n) for n in row) - rest:+,.0f} ／ 店の利益 {sum(N.values()) - sum(K.values()) - sum(v for k, v in A.items() if k != CN) - CT:+,.0f}")
    P('  合計 個数 ' + '・'.join(f"{k} {sum(row[n][0].get(k, [0, 0])[1] for n in row)}" for k in KS))
    if lost: P('  ※毎朝の集計と合わない行: ' + str(lost))
    P('')
if len(sys.argv) > 5: open(sys.argv[5], 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
