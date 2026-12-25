# -*- coding: utf-8 -*-
"""Facebook & Instagram（カタログ）をオフにしている商品の一覧（2026-12-25 ユーザー「1週間に1回とか定期的に出してほしい」）。
毎週月曜の作業と、広告を出した・出し直したと言われたときに使う。書き込みはしない（オン・オフはユーザー）。

1. Shopify（graphql_query・読み取り）。2329312 ＝ Facebook & Instagram のアプリ。182558359794 ＝ 同じ販売チャネルの公開先:
{ shop { primaryDomain { host } } vis: productsCount(query: "status:active published_status:2329312-visible") { count }
  hid: products(first: 40, query: "status:active published_status:2329312-hidden") { nodes { id title
    publishedOnPublication(publicationId: "gid://shopify/Publication/182558359794") } } }
2. 結果を保存して: python3 scripts/catalog_off_list.py <raw.json> [保存先]
   data/catalog-off.csv（いつ・なぜ・戻す条件）と突き合わせ、増えた商品・戻った商品も出す。変わっていたら csv を直す。
3. 配信中の広告の商品がオフに入っていたら、必ず「オンに戻してください」と伝える（budget-snapshots の最新の日付と突き合わせる）。"""
import csv, json, re, sys
BASE = __file__.rsplit('/scripts/', 1)[0]
def short(t): return re.sub(r'【[^】]*】', '', t).replace('LOOTY', '').strip()
def main(raw, save=None):
    d = json.load(open(raw)); d = d.get('data', d)
    assert d['shop']['primaryDomain']['host'] == 'looty-japan.com', d['shop']
    now = {n['id'].split('/')[-1]: short(n['title']) for n in d['hid']['nodes'] if not n['publishedOnPublication']}
    log = {r['商品ID']: r for r in csv.DictReader(open(BASE + '/data/catalog-off.csv', encoding='utf-8'))}
    rows = [r for r in csv.DictReader(open(BASE + '/data/budget-snapshots.csv', encoding='utf-8-sig'))]
    last = rows[-1]['snapshot_date']
    ads = {re.sub(r'\s*[vV]\d+.*$', '', r['campaign']) for r in rows if r['snapshot_date'] == last and float(r['daily_budget'] or 0) > 0}
    out = [f"いまオフの商品 {len(now)}つ（オン {d['vis']['count']}商品）"]
    for i, n in now.items():
        r = log.get(i); ad = '｜★広告を出している商品＝オンに戻す' if n in ads else ''
        out.append(f"・{n}｜{r['オフにした日']}｜{r['理由（実額）']}｜{r['おすすめ']}（{r['オンに戻す条件']}）{ad}" if r else f"・{n}｜★記録に無い（csv に足す）{ad}")
    for i, r in log.items():
        if i not in now: out.append(f"・{r['商品']}｜オンに戻っている（csv から消す）")
    if save: open(save, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('\n'.join(out))
if __name__ == '__main__': main(*sys.argv[1:])
