# 止まった決済の各行に付いている「まとめ買いの枠の段」（-1 = 1個購入・-2 = 2個購入・-3 = 3個購入）で分ける
import json, re, collections, datetime as dt
T = json.load(open('abandoned_tier_1208_1221_raw.json'))['data']; A = json.load(open('abandoned_orders_1208_1221_raw.json'))['data']
short = lambda t: re.sub(r'【[^】]*】|LOOTY', '', t or '').strip(); VIP = lambda t: 'VIP' in (t or '') or '優先配送' in (t or '')
def tier(x):
    for c in x['customAttributes']:
        if c['key'] == '_pumper_v2_basic-tier': return re.search(r'-(\d):', c['value']).group(1)
    return None
rows = []
for k in 'ab':
    assert len(T[k]['nodes']) == len(A[k]['nodes'])
    for n, a in zip(T[k]['nodes'], A[k]['nodes']):
        assert n['createdAt'] == a['createdAt']
        if n['completedAt']: continue
        L = [(short(p['title']), x['variantTitle'], x['quantity'], tier(x)) for x, p in zip(n['lineItems']['nodes'], a['lineItems']['nodes']) if not VIP(p['title'])]
        t = dt.datetime.fromisoformat(n['createdAt'].replace('Z', '+00:00')); near = []
        for o in a['customer']['orders']['nodes']:
            d = (dt.datetime.fromisoformat(o['createdAt'].replace('Z', '+00:00')) - t).total_seconds() / 60
            if -30 <= d <= 4320: near.append((round(d, 1), sum(x['quantity'] for x in o['lineItems']['nodes'] if not VIP(x['title'])), {short(x['title']) for x in o['lineItems']['nodes']}))
        rows.append((t + dt.timedelta(hours=9), L, near, float(n['totalPriceSet']['shopMoney']['amount']), [c['key'] for c in n['customAttributes']]))
def kind(L):
    q = sum(x[2] for x in L); ts = {x[3] for x in L}; 
    if q == 1: return 'A 1個'
    if len({x[0] for x in L}) > 1: return 'D 別の商品と一緒'
    if ts == {'1'}: return 'B 「1個購入」を2回入れて2個になった'
    if ts <= {'2', '3'}: return 'C 「2個・3個購入」を選んだ'
    return f'E 段の印なし・混ざり {sorted(map(str, ts))}'
out = []; w = out.append
for nm, S in (('全商品', rows), ('伸縮ガラスクリーナー', [r for r in rows if any(x[0] == '伸縮ガラスクリーナー' for x in r[1])])):
    w(f'■ {nm}: 連絡先まで入れて止まった決済 {len(S)}件（12/08〜21）')
    G = collections.defaultdict(list)
    for r in S: G[kind(r[1])].append(r)
    for k in sorted(G):
        one = sum(1 for r in G[k] if any(-30 <= n[0] <= 4320 and n[1] == 1 for n in r[2])); any_ = sum(1 for r in G[k] if r[2])
        w(f"  {k}: {len(G[k])}件｜そのあと（または直前に）買った {any_}（うち1個だけ {one}）・買っていない {len(G[k]) - any_}")
w('■ B の一覧')
for r in rows:
    if kind(r[1]).startswith('B'): w(f"  {r[0]:%m-%d %H:%M} {r[1][0][0]} {'+'.join(str(x[1])+'×'+str(x[2]) for x in r[1])} {r[3]:,.0f}円 {'引き出し' if '_monster_cart_used' in r[4] else ''} → {r[2][0][:2] if r[2] else '買っていない'}")
w('■ C の一覧')
for r in rows:
    if kind(r[1]).startswith('C'): w(f"  {r[0]:%m-%d %H:%M} {r[1][0][0]} {'+'.join(str(x[1])+'×'+str(x[2]) for x in r[1])} {r[3]:,.0f}円 {'引き出し' if '_monster_cart_used' in r[4] else ''} → {r[2][0][:2] if r[2] else '買っていない'}")
open('tier_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
# 買い終えた「色・サイズちがいで2個以上」の注文 31件（12/08〜21・orders_all の2つを合わせた793注文から）
D = json.load(open('done_mixed_tier_raw.json'))['data']['orders']['nodes']; c = collections.Counter(); one = []
for o in D:
    ts = {tier(x) for x in o['lineItems']['nodes']} - {None}
    k = '「1個購入」を2回' if ts == {'1'} else '「2個・3個購入」'; c[k] += 1
    if ts == {'1'}: one.append(o['name'])
B = [r for r in rows if kind(r[1]).startswith('B')]
ppl = lambda S: len({(r[0].strftime('%m-%d %H'), r[1][0][0]) for r in S})   # 同じ時間・同じ商品の続きの記録は1人と数える（目安）
cm = [r for r in rows if kind(r[1]).startswith('C') and len({x[1] for x in r[1]}) > 1]
nb = ppl([r for r in B if not r[2]])
add = [f'■ 色・サイズちがいで2個以上: 買い終えた {len(D)}注文 = {dict(c)}（1個購入を2回: {" ".join(one)}）',
       f'  「1個購入」を2回 → 止まった {len(B)}件（約{ppl(B)}人）・買い終えた {c["「1個購入」を2回"]}注文｜「2個・3個購入」で色ちがい → 止まった {len(cm)}件・買い終えた {c["「2個・3個購入」"]}注文',
       f'  「1個購入」を2回で、何も買わなかった人 約{nb}人／14日（全商品）= 1日 {nb/14:.1f}人・全員が1個買ったとして 粗利 約{nb/14*2992:,.0f}円/日（上限の目安）']
open('tier_1222.txt', 'a', encoding='utf-8').write('\n'.join(add) + '\n'); print('\n'.join(add))
