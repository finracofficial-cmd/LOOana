# -*- coding: utf-8 -*-
"""2026-12-18(金) をCSVへ追記。Shopify・Meta とも 12/19 00時台に取得（広告費はキャンペーン別の暫定・翌日に確定値へ上書きする）。
数字は取得ファイル（o1218/*_raw.json・会話の記録からそのまま保存）から読む。このスクリプトに売上の数字は書かない。
当日の変更（Meta の変更履歴と直読・JST）: 04:20〜04:22 予算の変更と2WAY防眩サンバイザーの停止／08:34 360°マルチクリップ車載スマホホルダーを停止／17:47 油膜除去＆撥水ガラスクリーナーを出稿・17:52 携帯電動シェーバーv3 を停止／18:48 ソーラー充電式トランクセンサーライトを出稿／23:10 快適マジックインソール v4-2 に広告C・23:46 高見えレザードアポケットv2 に広告B／23:56〜23:57 クリアビューレインガードフィルムv2 の広告セットを入れ替え／23:59 伸縮ガラスクリーナー 主・sabu 11,000→8,000（budget-snapshots 2026-12-18a〜f）
VIP特典の無料優先配送（gross 0円）は売上行に入れない。有料の優先配送は 1件（790円）。
返品: 商品行・全店の returns を assert で確かめる。
広告費ありで売上0: 360°マルチクリップ車載スマホホルダー（08:34 停止）・油膜除去＆撥水ガラスクリーナー（17:47〜）。ポータブルヒートシーラーは 12/17 から 4,480円。
バリエーション別原価: ナノ 白緑／黒桃・壁掛けディスペンサー（3本／2本）・クリア仕上げガラスクロス・防風あったか裏起毛パンツ・アーチフィット逆ヒールサンダル・ロングニトリル家事手袋・むくみ取りかっさ"""
import csv, json, re, collections
D='2026-12-18'; O='scripts/daily/o1218/'
nm=lambda t: re.sub(r'【[^】]*】','',t).replace('LOOTY','',1).strip()
nm0=nm; nm=lambda t: '4WAY' if nm0(t).startswith('4WAY 取り付けOK') else nm0(t)   # 4WAY ハンディファンは CSV では「4WAY」（8/28・11/5 と同じ名前）
raw=json.load(open(O+'sales_1218_raw.json'))['rows']
RET=[(nm(t),int(g),int(q),int(r)) for t,g,dc,q,r in raw if int(r)]
assert RET==[], RET   # 12/18 は返品なし
RETQ=0
RQ={}
SALES=[(nm(t),int(g),-int(dc),int(q)+RQ.get(nm(t),0)) for t,g,dc,q,_ in raw if int(g)]
VIP_GIFT_QTY=sum(int(r[3]) for r in raw if r[0].startswith('VIP特典'))
st=json.load(open(O+'store_1218_raw.json'))['rows'][0]
STORE_GROSS,STORE_DISC,STORE_ITEMS,STORE_RET,STORE_ORDERS=int(st[0]),-int(st[1]),int(st[2]),int(st[3]),int(st[4]); assert STORE_RET==0
assert sum(g for _,g,_,_ in SALES)==STORE_GROSS and sum(d for _,_,d,_ in SALES)==STORE_DISC
assert all(g%q==0 and (g//q==790 if n=='優先配送' else g//q in (3980,4480,4980,5980,6980,7980,8980)) for n,g,_,q in SALES if n!='壁掛けディスペンサー'), SALES
_dv=[(v,int(g),int(q)) for t,v,g,q in json.load(open(O+'var_1218_raw.json'))['rows'] if t and nm(t)=='壁掛けディスペンサー']   # 2本 5,980 と 3本 6,980 が混ざる日があるので、バリエーションごとに値段を確かめる（12/14 は売上なし）
assert all(g==q*(6980 if '3本' in v else 5980) for v,g,q in _dv) and sum(q for *_,q in _dv)==dict((n,q) for n,_,_,q in SALES).get('壁掛けディスペンサー',0), _dv
assert sum(q for *_,q in SALES)+VIP_GIFT_QTY-RETQ==STORE_ITEMS, (sum(q for *_,q in SALES),VIP_GIFT_QTY,RETQ,STORE_ITEMS)
var=collections.defaultdict(dict)
for t,v,g,_ in json.load(open(O+'var_1218_raw.json'))['rows']:
    if int(g): var[nm(t)][v]=int(g)
assert {n:sum(v.values()) for n,v in var.items()}=={n:g for n,g,_,_ in SALES}, 'バリエーション別の合計が商品別と一致しない'
GRP={'ナノガラス脱毛パッド':{'ピュアホワイト':'白緑','セージグリーン':'白緑','マットブラック':'黒桃','ピンク':'黒桃','ローズピンク':'黒桃','ベイビーピンク':'黒桃'},'高見えレザーヘッドレストフック':{'ブラック':'黒','ブラウン':'茶灰','グレー':'茶灰'}}
VAR=[]
for p,m in GRP.items():
    acc=collections.OrderedDict()
    for v,g in var.get(p,{}).items(): acc[m[v]]=acc.get(m[v],0)+g
    VAR+=[(p,k,g) for k,g in acc.items()]
for v,g in var.get('壁掛けディスペンサー',{}).items():   # セットの本数で原価が違う（3本／2本）
    k=[x for x in ('3本','2本') if x+'セット' in v]; assert len(k)==1, v; VAR.append(('壁掛けディスペンサー',k[0],g))
for v,g in var.get('すき間収納シートポケット',{}).items():   # 色で原価が違う（レッドだけ 956・ほかは 760）
    assert v.split(' / ')[0] in ('ベージュ','ブラック','ブラウン','レッド'), v; VAR.append(('すき間収納シートポケット','赤' if v.startswith('レッド') else '標準',g))
CLOTH={'ブラック / 20x30cm':'黒20','ブラック / 30x30cm':'30','グレー / 30x30cm':'30','グレー / 20x30cm':'灰20'}   # 原価 717／757／757／836
acc=collections.OrderedDict()
for v,g in var.get('クリア仕上げガラスクロス',{}).items(): acc[CLOTH[v]]=acc.get(CLOTH[v],0)+g
VAR+=[('クリア仕上げガラスクロス',k,g) for k,g in acc.items()]
ARCH={'21.0〜22.5cm':'21-22.5','23.0〜23.5cm':'23-23.5','24.0〜24.5cm':'24-24.5','24.5〜25.0cm':'24.5-25','25.5〜27.0cm':'25.5-27'}   # 原価 1,176／1,192／1,208／1,225／1,241
acc=collections.OrderedDict()
for v,g in var.get('アーチフィット逆ヒールサンダル',{}).items(): k=ARCH[v.split(' / ')[0]]; acc[k]=acc.get(k,0)+g
VAR+=[('アーチフィット逆ヒールサンダル',k,g) for k,g in acc.items()]
for v,g in var.get('ロングニトリル家事手袋',{}).items():   # キャラなし S691/M695/L700・キャラあり S708/M713/L717（色で同じ）
    c,k,sz=v.split(' / '); assert c in ('ブルー','ピンク') and k in ('キャラクターあり','キャラクターなし') and sz in ('S','M','L'), v
    VAR.append(('ロングニトリル家事手袋',('あり' if k=='キャラクターあり' else 'なし')+sz,g))
for v,g in var.get('防風あったか裏起毛パンツ',{}).items():   # サイズ別原価（S1140/M1148/L1219/XL1233/XXL1251・グレー/XL だけ 1338＝XL灰）
    c,sz=v.split(' / '); assert c in ('ブラック','グレー') and sz in ('S','M','L','XL','XXL'), v
    VAR.append(('防風あったか裏起毛パンツ','XL灰' if (c=='グレー' and sz=='XL') else sz,g))
for v,g in var.get('むくみ取りかっさ',{}).items():   # 色で原価が違う（シルバー 1,149／アメジスト 1,186／ピンク 858＝Shopify unitCost・12/13 取得・ic1213/relaunch/record_relaunch_1213.txt）
    assert v in ('シルバー','アメジスト','ピンク'), v; VAR.append(('むくみ取りかっさ',v,g))
AD={}
for l in open(O+'meta_camp_1217_1218_raw.txt'):
    if l.startswith(D+','):
        p=l.strip().split(',')
        if int(p[2]): AD[p[1]]=int(p[2])
b=json.load(open(O+'bands_vip_1218_raw.json'))['data']; BANDS=(b['all']['count'],b['b7']['count'],b['b8']['count'],b['b10']['count'])
assert all(b[k]['precision']=='EXACT' for k in ('all','b7','b8','b10')) and BANDS[0]==STORE_ORDERS, BANDS
ACCT=sum(AD.values())
existing=open('data/daily/daily_sales.csv').read(); assert f'\n{D},' not in existing, f'{D} 既に追記済み'
with open('data/daily/daily_sales.csv','a',newline='') as f:
    w=csv.writer(f); [w.writerow([D,n,g,d]) for n,g,d,_ in SALES]
with open('data/daily/daily_ad.csv','a',newline='') as f:
    w=csv.writer(f); [w.writerow([D,n,c]) for n,c in AD.items()]
with open('data/daily/daily_variant.csv','a',newline='') as f:
    w=csv.writer(f); [w.writerow([D,n,v,g]) for n,v,g in VAR]
with open('data/daily/daily_order_bands.csv','a',newline='\n') as f:
    f.write(','.join([D]+[str(x) for x in BANDS])+'\n')
net=STORE_GROSS-STORE_DISC
print('appended',D,'実売',net,'総額',STORE_GROSS,'値引',STORE_DISC,'広告',ACCT,'MER',round(net/ACCT,2),'注文',STORE_ORDERS,'個数',sum(q for *_,q in SALES),'VIP行',VIP_GIFT_QTY,'帯',BANDS)
print('VAR',VAR); print('広告キャンペーン', sorted(AD))
