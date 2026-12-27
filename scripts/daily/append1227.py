# -*- coding: utf-8 -*-
"""2026-12-27(日) をCSVへ追記。取得は 12/28 8時台（Meta・Shopify とも確定した値）。
数字は取得ファイル（o1227/*_raw.json・会話の記録からそのまま保存）から読む。返品 0。"""
import csv, json, re, collections
O='scripts/daily/o1227/'
nm0=lambda t: re.sub(r'【[^】]*】','',t).replace('LOOTY','',1).strip()
nm=lambda t: '4WAY' if nm0(t).startswith('4WAY 取り付けOK') else nm0(t)
S=json.load(open(O+'shop_1227_raw.json'))['data']
assert not S['v']['parseErrors'] and not S['st']['parseErrors']
MT=[]
for l in json.load(open(O+'meta_adv_1227_raw.json'))['data']['data'].splitlines()[1:]:
    if l.strip(): MT.append(next(csv.reader([l.strip()])))
AM={'d27':S['o']}
def bands(k):
    v=[float(n['totalPriceSet']['shopMoney']['amount']) for n in AM[k]['nodes']]; assert len(v)<100
    return len(v),sum(x>=7000 for x in v),sum(x>=8000 for x in v),sum(x>=10000 for x in v)
RETQ={'2026-12-27':{}}
PRICES=(3980,4480,4980,5980,6980,7980,8980)
NANO={'ピュアホワイト':'白緑','セージグリーン':'白緑','マットブラック':'黒桃','ピンク':'黒桃','ローズピンク':'黒桃','ベイビーピンク':'黒桃'}
HOOK={'ブラック':'黒','ブラウン':'茶灰','グレー':'茶灰'}
def group(p,v):
    if p=='ナノガラス脱毛パッド': return NANO[v]
    if p=='高見えレザーヘッドレストフック': return HOOK[v]
    if p=='防風あったか裏起毛パンツ':
        c,sz=v.split(' / '); assert c in ('ブラック','グレー') and sz in ('S','M','L','XL','XXL'),v
        return 'XL灰' if (c=='グレー' and sz=='XL') else sz
    if p=='すき間収納シートポケット': return '赤' if v.startswith('レッド') else '標準'
    if p=='クリア仕上げガラスクロス': return {'ブラック / 20x30cm':'黒20','ブラック / 30x30cm':'30','グレー / 30x30cm':'30','グレー / 20x30cm':'灰20'}[v]
    assert p not in ('壁掛けディスペンサー','アーチフィット逆ヒールサンダル','ロングニトリル家事手袋','むくみ取りかっさ'),(p,v)   # この2日には売れていない（売れた日は append1224.py の表を使う）
    return None
out=[]
for D,key in (('2026-12-27','d27'),):
    rows=[r for r in S['v']['tableData']['rows'] if r['day']==D]; st=[r for r in S['st']['tableData']['rows'] if r['day']==D][0]
    sales=collections.OrderedDict(); var=collections.OrderedDict(); vip=0
    for r in rows:
        if not r['product_title']: continue
        n=nm(r['product_title']); g,d,q=int(float(r['gross_sales'])),-int(float(r['discounts'])),int(r['net_items_sold'])
        if g==0: vip+=q if n.startswith('VIP特典') else 0; continue
        a=sales.setdefault(n,[0,0,0]); a[0]+=g; a[1]+=d; a[2]+=q
        k=group(n,r['product_variant_title'])
        if k: var[(n,k)]=var.get((n,k),0)+g
    for n,q in RETQ[D].items(): sales[n][2]+=q
    assert sum(a[0] for a in sales.values())==int(float(st['gross_sales'])) and sum(a[1] for a in sales.values())==-int(float(st['discounts'])),D
    assert sum(a[2] for a in sales.values())+vip-sum(RETQ[D].values())==int(st['net_items_sold']),(D,sum(a[2] for a in sales.values()),vip,st)
    bad=[(n,a) for n,a in sales.items() if a[2]<=0 or a[0]%a[2] or not (a[0]//a[2]==790 if n=='優先配送' else a[0]//a[2] in PRICES)]
    assert not bad,bad
    ad=collections.OrderedDict()
    for r in MT:
        if r[0]==D: ad[r[1]]=ad.get(r[1],0)+float(r[5])
    ad={c:round(v) for c,v in ad.items() if round(v)}
    b=bands(key); assert b[0]==int(st['orders']),(b,st['orders'])
    out.append((D,sales,var,ad,b,vip))
assert abs(sum(out[0][3].values())-135713)<=8,sum(out[0][3].values())
for f in ('daily_sales','daily_ad','daily_variant','daily_order_bands'):
    t=open(f'data/daily/{f}.csv',encoding='utf-8',newline='').read(); assert t.endswith('\n') and '\n2026-12-26,' in t and '\n2026-12-27,' not in t,f
for D,sales,var,ad,b,vip in out:
    with open('data/daily/daily_sales.csv','a',newline='') as f: csv.writer(f).writerows([D,n,a[0],a[1]] for n,a in sales.items())
    with open('data/daily/daily_ad.csv','a',newline='') as f: csv.writer(f).writerows([D,c,v] for c,v in ad.items())
    with open('data/daily/daily_variant.csv','a',newline='') as f: csv.writer(f).writerows([D,n,k,g] for (n,k),g in var.items())
    with open('data/daily/daily_order_bands.csv','a',newline='\n') as f: f.write(','.join([D]+[str(x) for x in b])+'\n')
    net=sum(a[0]-a[1] for a in sales.values()); print(D,'実売',net,'商品',len(sales),'個数',sum(a[2] for a in sales.values()),'VIP',vip,'広告費',sum(ad.values()),'キャンペーン',len(ad),'帯',b,'グループ',dict(var))
