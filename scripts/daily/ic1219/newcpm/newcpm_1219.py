# 12/19 09時台 ユーザー「他の商品もでだしcpmたかいの？ガラスクリーナーさぶ3とかは？」
# 今日 0時〜09:2x の広告ごとの見せる値段を、同じ年代×性別にほかの広告（出して3日以内の広告とカタログを除く）を出したときと比べる
import json, collections, math
d = json.load(open('meta_ad_agegender_1219_0924_raw.json'))['data']['data'].splitlines()[1:]
import csv, io
R = []
for row in csv.reader(io.StringIO('\n'.join(x.strip() for x in d))):
    camp, adset, adn, aid, age, g = row[:6]
    f = lambda x: 0.0 if x == 'null' else float(x)
    R.append(dict(camp=camp, adset=adset, ad=adn, id=aid, seg=(age, g), c=f(row[6]), i=f(row[7]), k=f(row[8]), v=f(row[9])))
NEW = {'52593676978812': ('伸縮ガラスクリーナー sabu 3', '12/19 00:11'),
       '52593663466412': ('快適マジックインソール v4-2 広告C', '12/18 23:27'),
       '52593667485212': ('高見えレザードアポケット v2 広告B', '12/18 23:50'),
       '52593672799012': ('クリアビューレインガードフィルム v2 - コピー 広告B', '12/19 00時台'),
       '52593614127212': ('ソーラー充電式トランクセンサーライト', '12/18 18:58'),
       '52593610209012': ('油膜除去＆撥水ガラスクリーナー', '12/18 17:53'),
       '52593388039812': ('ポータブルヒートシーラー v3', '12/17 16:35')}
PAIR = {'52574893796212': '伸縮ガラスクリーナー sabu 広告A（比べる元）',
        '52565416390412': '伸縮ガラスクリーナー 主 広告A',
        '52592594340212': '快適マジックインソール v4-2 広告B（比べる元）',
        '52592748447212': '高見えレザードアポケット v2 広告A（比べる元）'}
base = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
for r in R:
    if r['id'] in NEW or 'カタログ' in r['camp']: continue
    b = base[r['seg']]; b[0] += r['c']; b[1] += r['i']; b[2] += r['k']
bc = sum(b[0] for b in base.values()); bi = sum(b[1] for b in base.values()); bk = sum(b[2] for b in base.values())
out = [f"今日 0時〜09:2x（途中の数字）。ほかの広告（出して3日以内とカタログを除く）: 1,000回 {bc/bi*1000:,.0f}円・押す割合 {bk/bi:.2%}・1人 {bc/bk:.0f}円",
       "広告｜出した時刻｜広告費｜表示｜1,000回の値段｜同じ相手での値段（ほかの広告）｜比｜押す割合（同じ相手のほかの広告）｜1人呼ぶ値段"]
def show(aid, label, when=''):
    rows = [r for r in R if r['id'] == aid]
    c = sum(r['c'] for r in rows); i = sum(r['i'] for r in rows); k = sum(r['k'] for r in rows)
    if i == 0: return
    ec = sum(r['i'] * base[r['seg']][0] / base[r['seg']][1] for r in rows if base[r['seg']][1])
    ek = sum(r['i'] * base[r['seg']][2] / base[r['seg']][1] for r in rows if base[r['seg']][1])
    old = sum(r['i'] for r in rows if r['seg'][0] in ('45-54', '55-64', '65+')) / i
    out.append(f"{label}｜{when}｜{c:,.0f}円｜{i:,.0f}回｜{c/i*1000:,.0f}円｜{ec/i*1000:,.0f}円｜×{c/ec:.2f}｜{k/i:.2%}（{ek/i:.2%}）｜{(c/k if k else float('nan')):.0f}円（{k:.0f}クリック）｜45歳以上 {old:.0%}")
out.append('■ 出したばかりの広告')
for aid, (lab, when) in NEW.items(): show(aid, lab, when)
out.append('■ 比べる元（同じ商品の前からある広告）')
for aid, lab in PAIR.items(): show(aid, lab)
open('newcpm_1219.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
