# 伸縮ガラスクリーナーの「連絡先まで入れて止めた決済」と「買った注文」を 1個／2個以上で並べる
import json, collections, datetime
A = json.load(open('abandoned_1208_1222_raw.json'))['data']; V = json.load(open('orders_glass_1208_1222_raw.json'))['data']['v']['tableData']['rows']
st = collections.defaultdict(collections.Counter); det = []
for k in 'abc':
    for n in A[k]['nodes']:
        g = [x for x in n['lineItems']['nodes'] if '伸縮ガラスクリーナー' in x['title']]
        if not g or n['completedAt']: continue
        t = datetime.datetime.fromisoformat(n['createdAt'].replace('Z', '+00:00')) + datetime.timedelta(hours=9)
        q = sum(x['quantity'] for x in g); st[t.strftime('%m-%d')]['1' if q == 1 else '2+'] += 1
        det.append(f"{t:%m-%d %H:%M} {q}個 {n['totalPriceSet']['shopMoney']['amount']} {'+'.join(str(x['variantTitle']) for x in g)}")
bu = collections.defaultdict(collections.Counter)
for r in V: bu[r['day'][5:]]['1' if int(r['net_items_sold']) == 1 else '2+'] += int(r['orders'])
out = ['日｜買った（1個・2個以上）｜止めた（1個・2個以上）']
for d in sorted(set(bu) | set(st)): out.append(f"{d}｜{bu[d]['1']}・{bu[d]['2+']}｜{st[d]['1']}・{st[d]['2+']}")
T = lambda c, a, b: tuple(sum(c[d][k] for d in c if a <= d <= b) for k in ('1', '2+'))
out.append(f"12/08〜21 合計: 買った {T(bu,'12-08','12-21')}・止めた {T(st,'12-08','12-21')}")
out += det
open('stopped_1222.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
