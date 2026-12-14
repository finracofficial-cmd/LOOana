# -*- coding: utf-8 -*-
"""2026-12-14(月) をCSVへ追記。Shopify は 12/15 00時台・Meta は 08:30 に取得（00時台の取得は Meta の障害で 13時以降の広告費が 0 だった）。広告費はキャンペーン合算（data_query fresh・1日ずつ・暫定。scripts/daily/o1214/meta_camp_1213_1214_raw.txt）。
数字は取得ファイル（o1214/*_raw.json・会話の記録からそのまま保存）から読む。このスクリプトに売上の数字は書かない。
当日の変更（ユーザー・budget-snapshots 2026-12-14a〜d・Meta の変更履歴と直読）: 00:13〜00:19 伸縮ガラスクリーナー 主・sabu 9,500 ずつ・W固定スマホ車載ホルダー 主 5,000／-sab 9,500・クリアビューレインガードフィルムv2 8,000・ワイド水切りワイパー 8,000・2WAY防眩サンバイザー 12,000／11:14 車用ヒートシートクッションを停止／19:48 高見えレザードアポケットv2・19:59 高級車用ヘッドレスト＆腰用サポートを出稿（8,000 ずつ）。13時台〜18時台は Meta の障害で配信がほぼ止まった。
VIP特典の無料優先配送（gross 0円）は売上行に入れない。有料の優先配送はなし。
返品: 商品行・全店の returns を assert で確かめる。
広告費ありで売上0: 車用ヒートシートクッション（11:14 停止）・高級車用ヘッドレスト＆腰用サポート（出したばかり）。広告なしで売れた商品は sales_1214_raw.json のとおり。
バリエーション別原価: ナノ 白緑／黒桃・壁掛けディスペンサー（3本／2本）・クリア仕上げガラスクロス・防風あったか裏起毛パンツ・アーチフィット逆ヒールサンダル・ロングニトリル家事手袋・むくみ取りかっさ（シルバー 1,149／アメジスト 1,186／ピンク 858＝12/14 から）は取得ファイルから組み合わせ別に読む。"""
import csv, json, re, collections
D='2026-12-14'; O='scripts/daily/o1214/'
nm=lambda t: re.sub(r'【[^】]*】','',t).replace('LOOTY','',1).strip()
nm0=nm; nm=lambda t: '4WAY' if nm0(t).startswith('4WAY 取り付けOK') else nm0(t)   # 4WAY ハンディファンは CSV では「4WAY」（8/28・11/5 と同じ名前）
raw=json.load(open(O+'sales_1214_raw.json'))['rows']
RET=[(nm(t),int(g),int(q),int(r)) for t,g,dc,q,r in raw if int(r)]
assert RET==[], RET   # 12/14 は返品なし
RETQ=0
RQ={}
SALES=[(nm(t),int(g),-int(dc),int(q)+RQ.get(nm(t),0)) for t,g,dc,q,_ in raw if int(g)]
VIP_GIFT_QTY=sum(int(r[3]) for r in raw if r[0].startswith('VIP特典'))
st=json.load(open(O+'store_1214_raw.json'))['rows'][0]
STORE_GROSS,STORE_DISC,STORE_ITEMS,STORE_RET,STORE_ORDERS=int(st[0]),-int(st[1]),int(st[2]),int(st[3]),int(st[4]); assert STORE_RET==0
assert sum(g for _,g,_,_ in SALES)==STORE_GROSS and sum(d for _,_,d,_ in SALES)==STORE_DISC
assert all(g%q==0 and (g//q==790 if n=='優先配送' else g//q in (3980,4980,5980,6980,7980,8980)) for n,g,_,q in SALES if n!='壁掛けディスペンサー'), SALES
_dv=[(v,int(g),int(q)) for t,v,g,q in json.load(open(O+'var_1214_raw.json'))['rows'] if t and nm(t)=='壁掛けディスペンサー']   # 2本 5,980 と 3本 6,980 が混ざる日があるので、バリエーションごとに値段を確かめる（12/14 は売上なし）
assert all(g==q*(6980 if '3本' in v else 5980) for v,g,q in _dv) and sum(q for *_,q in _dv)==dict((n,q) for n,_,_,q in SALES).get('壁掛けディスペンサー',0), _dv
assert sum(q for *_,q in SALES)+VIP_GIFT_QTY-RETQ==STORE_ITEMS, (sum(q for *_,q in SALES),VIP_GIFT_QTY,RETQ,STORE_ITEMS)
var=collections.defaultdict(dict)
for t,v,g,_ in json.load(open(O+'var_1214_raw.json'))['rows']:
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
for l in open(O+'meta_camp_1213_1214_raw.txt'):
    if l.startswith(D+','):
        p=l.strip().split(',')
        if int(p[2]): AD[p[1]]=int(p[2])
b=json.load(open(O+'bands_vip_1214_raw.json'))['data']; BANDS=(b['all']['count'],b['b7']['count'],b['b8']['count'],b['b10']['count'])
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
