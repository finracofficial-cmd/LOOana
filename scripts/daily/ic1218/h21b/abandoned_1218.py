# -*- coding: utf-8 -*-
"""12/18 21時台 ユーザー「チェックアウト離脱をしらべてみて」。Admin API の abandonedCheckouts（連絡先を入れて止めた決済）を 12/04〜12/17 で数える。
取ったのは 作成時刻・完了時刻・金額・商品・個数・住所の有無（都道府県まで）だけ。名前・メール・電話は取っていない。"""
import json, collections, datetime, re
N = []
for f in ('abandoned_p1_raw.json', 'abandoned_p2_raw.json'):
    N += json.load(open(f))['data']['abandonedCheckouts']['nodes']
def jst(s): return datetime.datetime.fromisoformat(s.replace('Z', '+00:00')) + datetime.timedelta(hours=9)
def short(t):
    t = re.sub(r'【[^】]*】', '', t).replace('LOOTY', '').strip()
    return t
rows = []
for n in N:
    items = [x for x in n['lineItems']['nodes'] if not x['title'].startswith(('VIP特典', '優先配送'))]
    q = sum(x['quantity'] for x in items)
    prods = sorted({short(x['title']) for x in items})
    rows.append(dict(t=jst(n['createdAt']), done=n['completedAt'] is not None, amt=float(n['totalPriceSet']['shopMoney']['amount']),
                     q=q, prods=prods, addr=n['shippingAddress'] is not None))
days = (datetime.date(2026, 12, 18) - datetime.date(2026, 12, 4)).days
out = [f'# 連絡先を入れて止めた決済（abandonedCheckouts）12/04〜12/17・{len(rows)}件（{days}日・1日 {len(rows)/days:.1f}件）']
done = sum(r['done'] for r in rows)
out.append(f'  あとで買い直した（completedAt あり）: {done}件')
out.append(f"  住所まで入っていた: {sum(r['addr'] for r in rows)}件（{sum(r['addr'] for r in rows)/len(rows):.0%}）・住所なし（連絡先だけ）: {sum(not r['addr'] for r in rows)}件")
mq = sum(r['q'] >= 2 for r in rows)
out.append(f'  2個以上の決済: {mq}件（{mq/len(rows):.0%}）＝店の注文で2個以上は約2割')
amt = collections.Counter(int(r['amt']) for r in rows)
out.append('  金額: ' + '・'.join(f'{k:,}円 {v}件' for k, v in amt.most_common(8)))
pc = collections.Counter(p for r in rows for p in r['prods'])
out.append('  商品: ' + '・'.join(f'{k} {v}' for k, v in pc.most_common(15)))
hc = collections.Counter(r['t'].hour // 6 for r in rows)
out.append('  時間帯（6時間ごと）: ' + '・'.join(f'{h*6}〜{h*6+5}時 {hc[h]}' for h in range(4)))
dc = collections.Counter(r['t'].date() for r in rows)
out.append('  日ごと: ' + '・'.join(f"{d.strftime('%m/%d')} {dc[d]}" for d in sorted(dc)))
open('abandoned_1218.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
