# -*- coding: utf-8 -*-
"""[12/15終端の窓ビルダー] 2026-12-16 定例（昨日=12/15 火 実績。12/14の広告費は確定値に上書き済み＝fix1214ad.py）。実測のみ・毎回ゼロから積み直す。原価は9/20反映のCJ最新表（再調達原価ベース）。"""
import csv, collections, datetime, json, pickle
AD1215=150686  # キャンペーン合算（暫定・12/16 00時台取得・1日ずつ・o1215/meta_camp_1214_1215_raw.txt）。12/15 の Meta の変更は 09:20 高級車用ヘッドレスト＆腰用サポートの停止だけ（予算の変更なし・日予算の合計 150,900）
B='/home/user/LOOana/data/daily/'
COST={'高級車用ヘッドレスト＆腰用サポート':2103,'車用ヒートシートクッション':1614,'車用フロントガラス凍結防止カバー':1499,'右打ち用グリップトレーナー':960,'スライド式スティック茶こし':918,'ドアサイド収納ボックス':1083,'ワイパーリフレッシュツール':617,'ナノガラス爪やすり':710,'2WAY防眩サンバイザー':956,'クリア仕上げガラスクロス':836,'充電式ダブルミスト卓上加湿器':1954,'裏起毛タッチ防寒グローブ':778,'360°マルチクリップ車載スマホホルダー':914,'3WAY着る電気ブランケット':2152,'防風あったか裏起毛パンツ':1338,'すき間収納シートポケット':956,'アーチフィット逆ヒールサンダル':1176,'シリコンホールド膝サポーター':1586,'電動眉シェーバー':974,'4WAY':1730,'害虫ブロッカー':867,'形状記憶日傘':1309,'完全遮光・形状記憶':1309,'卓上冷感クーラー':1996,
'接触冷感UVパーカー':1434,'5WAY腰掛けファン':1848,'偏光・調光サングラス':893,'3WAYサーキュレーター':2485,
'接触冷感UVアームカバー':784,'健康サンダル':1162,'瞬間冷感ポンチョ':987,'ムダ毛シェーバー':2798,
'携帯電動シェーバー':1764,'バランスケアスリッパ':1304,'湯上がりガーゼワンピース':1968,'UV歯ブラシ除菌器':3240,
'優先配送':0,'瞬間冷却ハンディファン':2053,'完全遮光・接触冷感UVハット':1411,'ネックマッサージャー':3034,
'リカバリーサンダル':1309,'ナノバブルシャワーヘッド':2255,'姿勢サポートベルト':1429,'癒しの指圧マット':1648,
'スマートノーズEMS美顔器':2453,'W固定スマホ車載ホルダー':1069,'ジェットウォッシャー':1259,'ビジュアル耳かき':1625,'姿勢サポートチェア':1811,
'2WAYシートボックス':1547,'オートソープディスペンサー':3191,'スタイルアップインナー':1203,'快適マジックインソール':677,'むくみ取りかっさ':1149,'温感EMSフェイシャルワンド':2079,'4-in-1マルチクリーナー':2961,'ヘアドライタオル':859,'1秒折り畳みチェア':1455,'3D足臭リセットブラシ':598,'伸縮ガラスクリーナー':988,'ポータブルヒートシーラー':1119,'高見えレザーヘッドレストフック':1344,'もちふわ肉球サンダル':1165,'電動温熱カッサ':2483,'ハイウエストシェイプパンツ':845,'ロングニトリル家事手袋':700,'コードレスダブルミスト加湿器':1686,'高見えレザードアポケット':666,'伸縮ワックス洗車ブラシ':1600,'マグネットドアクッション':577,'ふわとろ高密度ブランケット':2842,'ファスナー修理キット':500,'コードレス毛玉クリーナー':1307,'ワイド水切りワイパー':963,'クリアビューレインガードフィルム':798}  # ドアクッション10/31出稿（4個入り1バリアント577）。ブランケットは10/31出稿・ノーマル2,842／ラージ3,887・4,703（販売が出たらバリアント加重・下でassert）  # 加湿器は10/20出稿（Shopify unitCost 1,686）・ドアポケット10/22出稿（全5色666）・洗車ブラシ10/23出稿（2色とも1,600）  # 手袋は仮置き（キャラなし691〜700／キャラあり708〜717）。販売が出たらバリアント加重に切り替える  # シェイプパンツはサイズ別原価845〜867。販売が出たらバリアント加重にする（下でassert）
PRICE={'高級車用ヘッドレスト＆腰用サポート':6980,'車用ヒートシートクッション':5980,'車用フロントガラス凍結防止カバー':4980,'右打ち用グリップトレーナー':3980,'スライド式スティック茶こし':3980,'ドアサイド収納ボックス':3980,'ワイパーリフレッシュツール':3980,'ナノガラス爪やすり':3980,'2WAY防眩サンバイザー':3980,'クリア仕上げガラスクロス':3980,'充電式ダブルミスト卓上加湿器':5980,'裏起毛タッチ防寒グローブ':3980,'360°マルチクリップ車載スマホホルダー':3980,'3WAY着る電気ブランケット':5980,'防風あったか裏起毛パンツ':3980,'すき間収納シートポケット':3980,'アーチフィット逆ヒールサンダル':3980,'シリコンホールド膝サポーター':4980,'電動眉シェーバー':3980,'4WAY':4980,'害虫ブロッカー':3980,'形状記憶日傘':4980,'完全遮光・形状記憶':4980,'卓上冷感クーラー':5980,
'接触冷感UVパーカー':3980,'5WAY腰掛けファン':4980,'偏光・調光サングラス':3980,'3WAYサーキュレーター':6980,
'接触冷感UVアームカバー':3980,'健康サンダル':4980,'瞬間冷感ポンチョ':3980,'携帯電動シェーバー':4980,
'バランスケアスリッパ':4980,'湯上がりガーゼワンピース':5980,'UV歯ブラシ除菌器':8980,'瞬間冷却ハンディファン':5980,
'完全遮光・接触冷感UVハット':4980,'ナノバブルシャワーヘッド':6980,'ネックマッサージャー':8980,
'リカバリーサンダル':3980,'姿勢サポートベルト':5980,'癒しの指圧マット':5980,'優先配送':536,
'ナノガラス脱毛パッド':3980,'ムダ毛シェーバー':6980,'壁掛けディスペンサー':6980,
'スマートノーズEMS美顔器':5980,'W固定スマホ車載ホルダー':3980,'ジェットウォッシャー':4980,'ビジュアル耳かき':4980,'姿勢サポートチェア':5980,
'2WAYシートボックス':4980,'オートソープディスペンサー':7980,'スタイルアップインナー':3980,'快適マジックインソール':3980,'むくみ取りかっさ':3980,'温感EMSフェイシャルワンド':5980,'4-in-1マルチクリーナー':6980,'ヘアドライタオル':3980,'1秒折り畳みチェア':4980,'3D足臭リセットブラシ':3980,'伸縮ガラスクリーナー':3980,'ポータブルヒートシーラー':3980,'高見えレザーヘッドレストフック':3980,'もちふわ肉球サンダル':3980,'電動温熱カッサ':6980,'ハイウエストシェイプパンツ':3980,'ロングニトリル家事手袋':3980,'コードレスダブルミスト加湿器':4980,'高見えレザードアポケット':3980,'伸縮ワックス洗車ブラシ':4980,'マグネットドアクッション':3980,'ふわとろ高密度ブランケット':6980,'ファスナー修理キット':3980,'コードレス毛玉クリーナー':4980,'ワイド水切りワイパー':3980,'クリアビューレインガードフィルム':3980}
MAP={'高級車用ヘッドレスト＆腰用サポート':'高級車用ヘッドレスト＆腰用サポート','車用ヒートシートクッション':'車用ヒートシートクッション','車用フロントガラス凍結防止カバー':'車用フロントガラス凍結防止カバー','右打ち用グリップトレーナー':'右打ち用グリップトレーナー','スライド式スティック茶こし':'スライド式スティック茶こし','ナノガラス爪やすり':'ナノガラス爪やすり','2WAY防眩サンバイザー':'2WAY防眩サンバイザー','クリア仕上げガラスクロス':'クリア仕上げガラスクロス','充電式ダブルミスト卓上加湿器':'充電式ダブルミスト卓上加湿器','裏起毛タッチ防寒グローブ':'裏起毛タッチ防寒グローブ','360°マルチクリップ車載スマホホルダー':'360°マルチクリップ車載スマホホルダー','スマートノーズEMS美顔器':'スマートノーズEMS美顔器v2','携帯電動シェーバー':'携帯電動シェーバーv2','防風あったか裏起毛パンツ':'防風あったか裏起毛パンツ','すき間収納シートポケット':'すき間収納シートポケット','アーチフィット逆ヒールサンダル':'アーチフィット逆ヒールサンダル','シリコンホールド膝サポーター':'シリコンホールド膝サポーター','ネックマッサージャー':'ネックマッサージャー2','4WAY':'4WAY 取り付けOK 小型瞬間冷却ハンディファン','完全遮光・形状記憶':'完全遮光・形状記憶・晴雨兼用・UV日傘',
'3WAYサーキュレーター':'3WAYサーキュレーター扇風機','壁掛けディスペンサー':'ディスペンサー',
'ヘアドライタオル':'高吸水・速乾ヘアドライタオル','ハイウエストシェイプパンツ':'ハイウエストシェイプパンツ','ロングニトリル家事手袋':'ロングニトリル家事手袋','コードレスダブルミスト加湿器':'コードレスダブルミスト加湿器','高見えレザードアポケット':'高見えレザードアポケット','伸縮ワックス洗車ブラシ':'伸縮ワックス洗車ブラシ','マグネットドアクッション':'マグネットドアクッション','ふわとろ高密度ブランケット':'ふわとろ高密度ブランケット','ファスナー修理キット':'ファスナー修理キット','コードレス毛玉クリーナー':'コードレス毛玉クリーナー','ワイド水切りワイパー':'ワイド水切りワイパー','クリアビューレインガードフィルム':'クリアビューレインガードフィルム'}
# バリアント別実測（2026-08-07にShopifyへ4窓それぞれクエリして取得）
VAR={'ナノガラス脱毛パッド':{'d1':(30,12),'d3':(69,34),'d7':(211,102),'d30':(867,381),'cum':(468,203)},
     '壁掛けディスペンサー':{'d1':(0,0),'d3':(0,2),'d7':(1,2),'d30':(32,10),'cum':(3,2)}}
VARCD={'高見えレザーヘッドレストフック':('2026-10-07',732)}  # 10/7からCJ原価732円（原価表: 商品$1.20＋送料$3.32）。Shopifyは10/16に732へ更新
VARC={'むくみ取りかっさ':(1149,1186,858),'ロングニトリル家事手袋':(691,695,700,708,713,717),'ナノガラス脱毛パッド':(757,740),'壁掛けディスペンサー':(2604,2114),'高見えレザーヘッドレストフック':(1275,1344),'防風あったか裏起毛パンツ':(1140,1338),'すき間収納シートポケット':(760,956),'クリア仕上げガラスクロス':(717,757,836),'アーチフィット逆ヒールサンダル':(1176,1192,1208,1225,1241)}  # ガラスクロス: 黒20 717／30（黒・灰）757／灰20 836（Shopify unitCost・11/27 取得。11/28 から加重）。 フック: ブラック1,275／ブラウン・グレー1,344（Shopify unitCost・9/9更新）。10/16から加重
# 窓内で売価が動いた商品はvariant別net_items_sold（返品0を実測確認済）を販売数として使用
PRICEBYDATE={'スマートノーズEMS美顔器':[('0000-00-00',5980),('2026-11-14',6980)],   # 11/14 16:51 値上げ（11/14 の販売は 18:45 の1件だけ＝6,980）
 'ネックマッサージャー':[('0000-00-00',9980),('2026-09-02',8980)],   # 9/02〜10/02は販売0件の間に値下げ（日付は窓の外）
 '優先配送':[('0000-00-00',536),('2026-08-23',790)],                       # 商品ページは590円だが実課金は536円のまま
 '接触冷感UVパーカー':[('0000-00-00',3980),('2026-08-14',4980),('2026-08-16',3980)],  # 8/13 09:58 値上げ → 8/15 07:10 戻し
 'ムダ毛シェーバー':[('0000-00-00',5980),('2026-07-28',6980)],     # 7/27 値上げ
 '3WAYサーキュレーター':[('0000-00-00',5980),('2026-08-03',6980)], # 8/02 値上げ
 '完全遮光・接触冷感UVハット':[('0000-00-00',5980),('2026-07-24',4980)],
 '姿勢サポートチェア':[('0000-00-00',7980),('2026-08-03',5980)],   # 8/04に5,980で広告再開
 '湯上がりガーゼワンピース':[('0000-00-00',4980),('2026-07-20',5980)]}
MIXEDDAY={'優先配送':{'2026-08-21':(536,790)},
 '接触冷感UVパーカー':{'2026-08-13':(3980,4980),'2026-08-15':(4980,3980)},         # 値上げ当日の新旧混在（旧価,新価）
 'ムダ毛シェーバー':{'2026-07-27':(5980,6980)},
 '3WAYサーキュレーター':{'2026-08-02':(5980,6980)},
 '湯上がりガーゼワンピース':{'2026-07-19':(4980,5980)}}
def price_on(n,d):
    r=None
    for since,p in PRICEBYDATE[n]:
        if d>=since: r=p
    return r
def mixed_qty(g,p_old,p_new):
    for b in range(0, g//p_new + 1):
        rem=g-b*p_new
        if rem%p_old==0: return rem//p_old+b
    raise AssertionError(('混在日を分解できない',g,p_old,p_new))
HOL={'2026-07-20','2026-08-11','2026-09-21','2026-09-22','2026-09-23','2026-10-12','2026-11-03','2026-11-23'}  # 海の日・山の日・敬老の日・国民の休日・秋分の日・スポーツの日・文化の日・勤労感謝の日
WD=['月','火','水','木','金','土','日']; wd=lambda d: WD[datetime.date(*map(int,d.split('-'))).weekday()]
S=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0]))
for r in csv.DictReader(open(B+'daily_sales.csv',encoding='utf-8')):
    S[r['name']][r['date']][0]+=int(r['gross']); S[r['name']][r['date']][1]+=int(r['disc'])
V=collections.defaultdict(lambda: collections.defaultdict(int))   # V[商品][日付][原価グループ]
for r in csv.DictReader(open(B+'daily_variant.csv',encoding='utf-8')):
    V[r['name']][r['date']] = V[r['name']].get(r['date'],{}) if isinstance(V[r['name']].get(r['date']),dict) else {}
VG=collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(int)))
for r in csv.DictReader(open(B+'daily_variant.csv',encoding='utf-8')):
    VG[r['name']][r['date']][r['cost_group']] += int(r['gross'])
AD=collections.defaultdict(lambda: collections.defaultdict(float))
for r in csv.DictReader(open(B+'daily_ad.csv',encoding='utf-8')):
    AD[r['campaign']][r['date']]+=float(r['cost'])
ALLD=sorted({d for v in S.values() for d in v})
END='2026-12-15'; ALLD=[d for d in ALLD if d<=END]
D1=ALLD[-1:]; D3=ALLD[-3:]; D7=ALLD[-7:]; D30=ALLD[-30:]
assert D1==['2026-12-15'] and D3[0]=='2026-12-13' and D7[0]=='2026-12-09', (D1,D3[0],D7[0])
assert len(D30)==30 and D30[0]=='2026-11-16', (len(D30),D30[0])
# アーチフィット: サイズ別原価（Shopify unitCost・12/06 00時台に取り直し: 21.0〜22.5cm 1,176／23.0〜23.5 1,192／24.0〜24.5 1,208／24.5〜25.0 1,225／25.5〜27.0 1,241）。11/19 の1個（21.0〜22.5cm）と 12/05 の1個（24.0〜24.5cm）から、日ごとのサイズ別の行（daily_variant.csv）で加重する
assert not any(S['ふわとろ高密度ブランケット'][d][0] for d in S['ふわとろ高密度ブランケット']), 'ブランケットに販売あり→バリアント別原価（ノーマル2,842／ラージ3,887・4,703）で加重すること'
assert not any('シェイプパンツ' in n and any(S[n][d][0] for d in S[n]) for n in S), 'シェイプパンツに販売あり→バリアント別原価で加重すること'
# 家事手袋: 10/29に初販売1個（ブルー/キャラクターなし/L・Shopify unitCost 700）→ COST 700 はその実測値。2個目以降が出たらバリアント加重にする
# 12/06 に2個目（ブルー/キャラクターあり/S・708）→ 12/09 07時台から バリエーション別原価（キャラなし S691/M695/L700・キャラあり S708/M713/L717＝Shopify unitCost 12/09 取得・色で同じ）で加重。daily_variant.csv に 10/29 と 12/06 の行を足した
STORE={d: sum(v[d][0]-v[d][1] for v in S.values() if d in v) for d in ALLD}
GROSSD={d: sum(v[d][0] for v in S.values() if d in v) for d in ALLD}
base=[d for d in ALLD[-30:] if d not in HOL]
byw=collections.defaultdict(list)
for d in base: byw[wd(d)].append(STORE[d])
avg=sum(STORE[d] for d in base)/len(base)
IDX={k: sum(v)/len(v)/avg*100 for k,v in byw.items()}
WIN={}
def qty(n,days,key):
    assert key in WIN and days==WIN[key], f'窓キー取り違え key={key}'
    g=sum(S[n][d][0] for d in days if d in S[n])
    if g==0: return 0,0
    if n in VARC:
        # 窓ごとの手打ちをやめ、日次バリアントCSVから毎回積み直す（冪等）
        GP={'むくみ取りかっさ':{'シルバー':3980,'アメジスト':3980,'ピンク':3980},'ナノガラス脱毛パッド':{'白緑':3980,'黒桃':3980},'高見えレザーヘッドレストフック':{'黒':3980,'茶灰':3980},
            '壁掛けディスペンサー':{'3本':6980,'2本':5980},
            '防風あったか裏起毛パンツ':{'S':3980,'M':3980,'L':3980,'XL':3980,'XL灰':3980,'XXL':3980},'すき間収納シートポケット':{'標準':3980,'赤':3980},'クリア仕上げガラスクロス':{'黒20':3980,'30':3980,'灰20':3980},'ロングニトリル家事手袋':{'なしS':3980,'なしM':3980,'なしL':3980,'ありS':3980,'ありM':3980,'ありL':3980},'アーチフィット逆ヒールサンダル':{'21-22.5':3980,'23-23.5':3980,'24-24.5':3980,'24.5-25':3980,'25.5-27':3980}}
        CG={'むくみ取りかっさ':{'シルバー':1149,'アメジスト':1186,'ピンク':858},   # Shopify unitCost（12/11 取得・ic1211/relaunch/record_relaunch_1211.txt）。12/11 より前の販売は 10/24 まで＝30日の窓の外
            'ナノガラス脱毛パッド':{'白緑':VARC[n][0],'黒桃':VARC[n][1]},'高見えレザーヘッドレストフック':{'黒':VARC[n][0],'茶灰':VARC[n][1]},
            '壁掛けディスペンサー':{'3本':VARC[n][0],'2本':VARC[n][1]},
            '防風あったか裏起毛パンツ':{'S':1140,'M':1148,'L':1219,'XL':1233,'XL灰':1338,'XXL':1251},   # Shopify unitCost（11/11取得）。XL灰＝グレー/XLだけ1,338
            'すき間収納シートポケット':{'標準':760,'赤':956},'クリア仕上げガラスクロス':{'黒20':717,'30':757,'灰20':836},'ロングニトリル家事手袋':{'なしS':691,'なしM':695,'なしL':700,'ありS':708,'ありM':713,'ありL':717},'アーチフィット逆ヒールサンダル':{'21-22.5':1176,'23-23.5':1192,'24-24.5':1208,'24.5-25':1225,'25.5-27':1241}}   # ベージュ・ブラック・ブラウン760／レッド956
        q=0; cost=0; chk=0
        for d in days:
            for grp,gg in VG[n].get(d,{}).items():
                if not gg: continue
                x=gg/GP[n][grp]
                assert abs(x-round(x))<1e-6,(n,d,grp,gg)
                x=round(x); q+=x; cost+=x*(VARCD[n][1] if n in VARCD and d>=VARCD[n][0] else CG[n][grp]); chk+=gg
        assert chk==g,(n,key,chk,g)   # バリアント合計 = その窓の gross
        return q, cost
    if n in PRICEBYDATE:
        q=0
        for d in days:
            gd=S[n][d][0] if d in S[n] else 0
            if not gd: continue
            if n in MIXEDDAY and d in MIXEDDAY[n]:
                q+=mixed_qty(gd,*MIXEDDAY[n][d]); continue
            pd=price_on(n,d); x=gd/pd
            assert abs(x-round(x))<1e-6,(n,d,gd,pd)
            q+=round(x)
        return q, q*COST[n]
    q=g/PRICE[n]; assert abs(q-round(q))<1e-6,(n,key,g,PRICE[n]); q=round(q)
    return q, q*COST[n]
def agg(days,key):
    sal={};dsc={};qt={};cst={}
    for n,v in S.items():
        if n=='': continue
        g=sum(v[d][0] for d in days if d in v); dc=sum(v[d][1] for d in days if d in v)
        if g==0 and dc==0: continue
        sal[n]=g-dc; dsc[n]=dc; qt[n],cst[n]=qty(n,days,key)
    return sal,dsc,qt,cst
CUM=[d for d in ALLD if d>='2026-12-01']   # 当月累積 = 12月（15日目）
assert len(CUM)==15 and CUM[0]=='2026-12-01'
WIN.update(d1=D1,d3=D3,d7=D7,d30=D30,cum=CUM)
N1,DC1,Q1,K1=agg(D1,'d1'); N3,DC3,Q3,K3=agg(D3,'d3')
N7,DC7,Q7,K7=agg(D7,'d7'); N30,DC30,Q30,K30=agg(D30,'d30')
NC,DCC,QC,KC=agg(CUM,'cum')
for lbl,N,days in [('前日',N1,D1),('3日',N3,D3),('7日',N7,D7),('30日',N30,D30),('当月累積',NC,CUM)]:
    assert sum(N.values())==sum(STORE[d] for d in days),(lbl,)
MULTI={'健康サンダル':('健康サンダル','健康サンダルv2'),'伸縮ワックス洗車ブラシ':('伸縮ワックス洗車ブラシ','伸縮ワックス洗車ブラシv2'),'高見えレザードアポケット':('高見えレザードアポケット','高見えレザードアポケットv2'),'高見えレザーヘッドレストフック':('高見えレザーヘッドレストフック','高見えレザーヘッドレストフックv2','高見えレザーヘッドレストフックv3','高見えレザーヘッドレストフックv4','高見えレザーヘッドレストフックv5'),   # 11/15 v2 で再開・11/16 v3（配信0）→ v4（22時台に停止）・11/18 v5。全部を足す
       'ポータブルヒートシーラー':('ポータブルヒートシーラー','ポータブルヒートシーラーv2'),   # 11/18 v2（新規キャンペーン）
       '壁掛けディスペンサー':('ディスペンサー','ディスペンサーv2','ディスペンサーv3'),   # 11/18 23時台 v2（新規キャンペーン）・12/09 18:58 v3（新しい動画・型 D）
       '快適マジックインソール':('快適マジックインソール','快適マジックインソールv2','快適マジックインソール v3','快適マジックインソール v4'),
       'クリア仕上げガラスクロス':('クリア仕上げガラスクロス','クリア仕上げガラスクロス v2'),
       'コードレス毛玉クリーナー':('コードレス毛玉クリーナー','コードレス毛玉クリーナーv2'),   # 11/22 14:4x v2（新規キャンペーン・新しい動画）。旧は 11/3〜5
       'UV歯ブラシ除菌器':('UV歯ブラシ除菌器','UV歯ブラシ除菌器 v2'),   # 11/22 15時台 v2（新規キャンペーン）。旧は 11/12
       'クリアビューレインガードフィルム':('クリアビューレインガードフィルム','クリアビューレインガードフィルムv2'),   # 11/23 16時台 v2（C1・新規キャンペーン・同じ動画素材）。旧は 11/5〜12
       '姿勢サポートチェア':('姿勢サポートチェア','姿勢サポートチェアv2'),
       '3WAY着る電気ブランケット':('3WAY着る電気ブランケット','3WAY着る電気ブランケットv2'),   # 11/25 14:48 v2（D・新しい動画・ボタン「詳しくはこちら」）。旧は 11/9〜18（11/18 にキャンペーン削除）
       '2WAYシートボックス':('2WAYシートボックス','2WAYシートボックスv2'),
       '裏起毛タッチ防寒グローブ':('裏起毛タッチ防寒グローブ','裏起毛タッチ防寒グローブV2'),
       'ビジュアル耳かき':('ビジュアル耳かき','ビジュアル耳かきv2'),
       '防風あったか裏起毛パンツ':('防風あったか裏起毛パンツ','防風あったか裏起毛パンツv2'),   # 12/11 10:35 v2（C1・同じ動画・5,000円）
       'むくみ取りかっさ':('むくみ取りかっさ','むくみ取りかっさv2')}   # 12/11 10:47 v2（D・新しい動画・5,000円）   # 12/01 16:52 v2（D・新しい動画）。旧は 8/28〜9/1   # 11/30 17:38 V2（D・新しい動画）。旧は 11/17〜18   # 11/25 15:12 v2（C1・同じ動画素材）。旧は 8/6〜9/9・10/29・11/11   # 11/24 21時台 v2（C1・新規キャンペーン・同じ動画素材）。旧は 8/4〜11/11
def A(days,n):
    if n in MULTI: return sum(AD[c].get(d,0) for c in MULTI[n] for d in days)
    return sum(AD[MAP.get(n,n)].get(d,0) for d in days)
def CAT(days): return sum(AD[c].get(d,0) for c in ('カタログ全部（テスト）','カタログ全部（テスト） 夏以外') for d in days)
def ACCT(days): return sum(sum(AD[c].get(d,0) for c in AD) for d in days)
# 11/13の縦照合（全店1クエリ実測 gross 291,450円 / 値引 8,963円 / 注文58件 / 点数74（VIP特典7・加湿器の返品1））。11/12は gross 336,940 / 値引 10,746 / 68件
assert GROSSD['2026-11-05']==461960 and sum(S[n]['2026-11-05'][1] for n in S if '2026-11-05' in S[n])==19069
assert GROSSD['2026-11-04']==418140 and sum(S[n]['2026-11-04'][1] for n in S if '2026-11-04' in S[n])==20162
assert GROSSD['2026-11-06']==530580 and sum(S[n]['2026-11-06'][1] for n in S if '2026-11-06' in S[n])==20707
assert GROSSD['2026-11-07']==501240 and sum(S[n]['2026-11-07'][1] for n in S if '2026-11-07' in S[n])==18512
assert GROSSD['2026-11-08']==598010 and sum(S[n]['2026-11-08'][1] for n in S if '2026-11-08' in S[n])==17913
assert GROSSD['2026-11-09']==405870 and sum(S[n]['2026-11-09'][1] for n in S if '2026-11-09' in S[n])==11743
assert GROSSD['2026-11-10']==375780 and sum(S[n]['2026-11-10'][1] for n in S if '2026-11-10' in S[n])==10547
assert GROSSD['2026-11-11']==346920 and sum(S[n]['2026-11-11'][1] for n in S if '2026-11-11' in S[n])==8756
assert GROSSD['2026-11-12']==336940 and sum(S[n]['2026-11-12'][1] for n in S if '2026-11-12' in S[n])==10746
assert GROSSD['2026-11-13']==291450 and sum(S[n]['2026-11-13'][1] for n in S if '2026-11-13' in S[n])==8963
assert GROSSD['2026-11-14']==328270 and sum(S[n]['2026-11-14'][1] for n in S if '2026-11-14' in S[n])==8759
assert GROSSD['2026-11-15']==442620 and sum(S[n]['2026-11-15'][1] for n in S if '2026-11-15' in S[n])==20010
assert GROSSD['2026-11-16']==446830 and sum(S[n]['2026-11-16'][1] for n in S if '2026-11-16' in S[n])==15724
assert GROSSD['2026-11-17']==323120 and sum(S[n]['2026-11-17'][1] for n in S if '2026-11-17' in S[n])==8756
assert GROSSD['2026-11-18']==382840 and sum(S[n]['2026-11-18'][1] for n in S if '2026-11-18' in S[n])==14929
assert GROSSD['2026-11-19']==361300 and sum(S[n]['2026-11-19'][1] for n in S if '2026-11-19' in S[n])==16520
assert GROSSD['2026-11-20']==346400 and sum(S[n]['2026-11-20'][1] for n in S if '2026-11-20' in S[n])==8955
assert GROSSD['2026-11-21']==392240 and sum(S[n]['2026-11-21'][1] for n in S if '2026-11-21' in S[n])==15325
assert GROSSD['2026-11-22']==444730 and sum(S[n]['2026-11-22'][1] for n in S if '2026-11-22' in S[n])==15527   # 全店1クエリ（o1122/store_1122_raw.json）と同じ
assert GROSSD['2026-11-23']==458730 and sum(S[n]['2026-11-23'][1] for n in S if '2026-11-23' in S[n])==12942   # 全店1クエリ（o1123/store_1123_raw.json）と同じ
assert GROSSD['2026-11-24']==359280 and sum(S[n]['2026-11-24'][1] for n in S if '2026-11-24' in S[n])==9751   # 全店1クエリ（o1124/store_1124_raw.json）と同じ
assert GROSSD['2026-11-25']==318350 and sum(S[n]['2026-11-25'][1] for n in S if '2026-11-25' in S[n])==8759   # 全店1クエリ（o1125/store_1125_raw.json）と同じ
assert GROSSD['2026-11-27']==332140 and sum(S[n]['2026-11-27'][1] for n in S if '2026-11-27' in S[n])==6368   # 全店1クエリ（o1127/store_1127_raw.json）と同じ
_st=json.load(open('scripts/daily/o1128/store_1128_raw.json'))['rows'][0]
assert GROSSD['2026-11-28']==int(_st[0]) and sum(S[n]['2026-11-28'][1] for n in S if '2026-11-28' in S[n])==-int(_st[1])   # 全店1クエリ（o1128/store_1128_raw.json）と同じ
_st=json.load(open('scripts/daily/o1129/store_1129_raw.json'))['rows'][0]
assert GROSSD['2026-11-29']==int(_st[0]) and sum(S[n]['2026-11-29'][1] for n in S if '2026-11-29' in S[n])==-int(_st[1])   # 全店1クエリ（o1129/store_1129_raw.json）と同じ
_st=json.load(open('scripts/daily/o1130/store_1130_raw.json'))['rows'][0]
assert GROSSD['2026-11-30']==int(_st[0]) and sum(S[n]['2026-11-30'][1] for n in S if '2026-11-30' in S[n])==-int(_st[1])   # 全店1クエリ（o1130/store_1130_raw.json）と同じ
_st=json.load(open('scripts/daily/o1201/store_1201_raw.json'))['rows'][0]
assert GROSSD['2026-12-01']==int(_st[0]) and sum(S[n]['2026-12-01'][1] for n in S if '2026-12-01' in S[n])==-int(_st[1])   # 全店1クエリ（o1201/store_1201_raw.json）と同じ
_st=json.load(open('scripts/daily/o1202/store_1202_raw.json'))['rows'][0]
assert GROSSD['2026-12-02']==int(_st[0]) and sum(S[n]['2026-12-02'][1] for n in S if '2026-12-02' in S[n])==-int(_st[1])   # 全店1クエリ（o1202/store_1202_raw.json）と同じ
_st=json.load(open('scripts/daily/o1203/store_1203_raw.json'))['rows'][0]
assert GROSSD['2026-12-03']==int(_st[0]) and sum(S[n]['2026-12-03'][1] for n in S if '2026-12-03' in S[n])==-int(_st[1])   # 全店1クエリ（o1203/store_1203_raw.json）と同じ
_st=json.load(open('scripts/daily/o1204/store_1204_raw.json'))['rows'][0]
assert GROSSD['2026-12-04']==int(_st[0]) and sum(S[n]['2026-12-04'][1] for n in S if '2026-12-04' in S[n])==-int(_st[1])   # 全店1クエリ（o1204/store_1204_raw.json）と同じ
_st=json.load(open('scripts/daily/o1205/store_1205_raw.json'))['rows'][0]
assert GROSSD['2026-12-05']==int(_st[0]) and sum(S[n]['2026-12-05'][1] for n in S if '2026-12-05' in S[n])==-int(_st[1])   # 全店1クエリ（o1205/store_1205_raw.json）と同じ
_st=json.load(open('scripts/daily/o1206/store_1206_raw.json'))['rows'][0]
assert GROSSD['2026-12-06']==int(_st[0]) and sum(S[n]['2026-12-06'][1] for n in S if '2026-12-06' in S[n])==-int(_st[1])   # 全店1クエリ（o1206/store_1206_raw.json）と同じ
_st=json.load(open('scripts/daily/o1207/store_1207_raw.json'))['rows'][0]
assert GROSSD['2026-12-07']==int(_st[0]) and sum(S[n]['2026-12-07'][1] for n in S if '2026-12-07' in S[n])==-int(_st[1])   # 全店1クエリ（o1207/store_1207_raw.json）と同じ
_st=json.load(open('scripts/daily/o1208/store_1208_raw.json'))['rows'][0]
assert GROSSD['2026-12-08']==int(_st[0]) and sum(S[n]['2026-12-08'][1] for n in S if '2026-12-08' in S[n])==-int(_st[1])   # 全店1クエリ（o1208/store_1208_raw.json）と同じ
_st=json.load(open('scripts/daily/o1209/store_1209_raw.json'))['rows'][0]
assert GROSSD['2026-12-09']==int(_st[0]) and sum(S[n]['2026-12-09'][1] for n in S if '2026-12-09' in S[n])==-int(_st[1])   # 全店1クエリ（o1209/store_1209_raw.json）と同じ
_st=json.load(open('scripts/daily/o1210/store_1210_raw.json'))['rows'][0]
assert GROSSD['2026-12-10']==int(_st[0]) and sum(S[n]['2026-12-10'][1] for n in S if '2026-12-10' in S[n])==-int(_st[1])   # 全店1クエリ（o1210/store_1210_raw.json）と同じ
_st=json.load(open('scripts/daily/o1211/store_1211_raw.json'))['rows'][0]
assert GROSSD['2026-12-11']==int(_st[0]) and sum(S[n]['2026-12-11'][1] for n in S if '2026-12-11' in S[n])==-int(_st[1])   # 全店1クエリ（o1211/store_1211_raw.json）と同じ
_st=json.load(open('scripts/daily/o1213/store_1213_raw.json'))['rows'][0]
assert GROSSD['2026-12-13']==int(_st[0]) and sum(S[n]['2026-12-13'][1] for n in S if '2026-12-13' in S[n])==-int(_st[1])   # 全店1クエリ（o1213/store_1213_raw.json）と同じ
_st=json.load(open('scripts/daily/o1214/store_1214_raw.json'))['rows'][0]
assert GROSSD['2026-12-14']==int(_st[0]) and sum(S[n]['2026-12-14'][1] for n in S if '2026-12-14' in S[n])==-int(_st[1])   # 全店1クエリ（o1214/store_1214_raw.json）と同じ
_st=json.load(open('scripts/daily/o1215/store_1215_raw.json'))['rows'][0]
assert GROSSD['2026-12-15']==int(_st[0]) and sum(S[n]['2026-12-15'][1] for n in S if '2026-12-15' in S[n])==-int(_st[1])   # 全店1クエリ（o1215/store_1215_raw.json）と同じ
assert abs(ACCT(D1)-AD1215)<1, ('12/15 広告費 照合', ACCT(D1))
assert abs(sum(AD[c].get('2026-12-14',0) for c in AD)-122758)<1, '12/14確定'
assert abs(sum(AD[c].get('2026-12-13',0) for c in AD)-182211)<1, '12/13確定'
assert abs(sum(AD[c].get('2026-12-12',0) for c in AD)-155554)<1, '12/12確定'
assert abs(sum(AD[c].get('2026-12-10',0) for c in AD)-169225)<1, '12/10確定'
assert abs(sum(AD[c].get('2026-12-09',0) for c in AD)-191740)<1, '12/09確定'
assert abs(sum(AD[c].get('2026-12-08',0) for c in AD)-184119)<1, '12/08確定'
assert abs(sum(AD[c].get('2026-12-07',0) for c in AD)-182801)<1, '12/07確定'
assert abs(sum(AD[c].get('2026-12-06',0) for c in AD)-224055)<1, '12/06確定'
assert abs(sum(AD[c].get('2026-12-05',0) for c in AD)-191049)<1, '12/05確定'
assert abs(sum(AD[c].get('2026-12-04',0) for c in AD)-180488)<1, '12/04確定'
assert abs(sum(AD[c].get('2026-12-03',0) for c in AD)-201421)<1, '12/03確定'
assert abs(sum(AD[c].get('2026-12-02',0) for c in AD)-181938)<1, '12/02確定'
assert abs(sum(AD[c].get('2026-12-01',0) for c in AD)-222672)<1, '12/01確定'
assert abs(sum(AD[c].get('2026-11-30',0) for c in AD)-178904)<1, '11/30確定'
assert abs(sum(AD[c].get('2026-11-29',0) for c in AD)-192809)<1, '11/29確定'
assert abs(sum(AD[c].get('2026-11-27',0) for c in AD)-179642)<1, '11/27確定'
assert abs(sum(AD[c].get('2026-11-28',0) for c in AD)-178000)<1, '11/28確定'
assert abs(sum(AD[c].get('2026-11-26',0) for c in AD)-167506)<1, '11/26確定'
assert abs(sum(AD[c].get('2026-11-25',0) for c in AD)-179115)<1, '11/25確定'
assert abs(sum(AD[c].get('2026-11-24',0) for c in AD)-196958)<1, '11/24確定'
assert abs(sum(AD[c].get('2026-11-23',0) for c in AD)-215163)<1, '11/23確定'
assert abs(sum(AD[c].get('2026-11-22',0) for c in AD)-215639)<1, '11/22確定'
assert abs(sum(AD[c].get('2026-11-21',0) for c in AD)-183228)<1, '11/21確定'
assert abs(sum(AD[c].get('2026-11-20',0) for c in AD)-167309)<1, '11/20確定'
assert abs(sum(AD[c].get('2026-11-19',0) for c in AD)-191453)<1, '11/19確定'
assert abs(sum(AD[c].get('2026-11-18',0) for c in AD)-198534)<1, '11/18確定'
assert abs(sum(AD[c].get('2026-11-17',0) for c in AD)-196594)<1, '11/17確定'
assert abs(sum(AD[c].get('2026-11-16',0) for c in AD)-185255)<1, '11/16確定'
assert abs(sum(AD[c].get('2026-11-15',0) for c in AD)-181491)<1, '11/15確定'
assert abs(sum(AD[c].get('2026-11-14',0) for c in AD)-163714)<1, '11/14確定'
assert abs(sum(AD[c].get('2026-11-13',0) for c in AD)-145978)<1, '11/13確定'
assert abs(sum(AD[c].get('2026-11-12',0) for c in AD)-183496)<1, '11/12確定'
assert abs(sum(AD[c].get('2026-11-11',0) for c in AD)-190465)<1, '11/11確定'
assert abs(sum(AD[c].get('2026-11-10',0) for c in AD)-165869)<1, '11/10確定'
assert abs(sum(AD[c].get('2026-11-09',0) for c in AD)-200083)<1, '11/09確定'
assert abs(sum(AD[c].get('2026-11-08',0) for c in AD)-241135)<1, '11/08確定'
assert abs(sum(AD[c].get('2026-11-07',0) for c in AD)-198251)<1, '11/07確定'
assert abs(sum(AD[c].get('2026-11-06',0) for c in AD)-188737)<1, '11/06確定'
assert abs(sum(AD[c].get('2026-11-05',0) for c in AD)-203877)<1, '11/05確定'
assert abs(sum(AD[c].get('2026-11-04',0) for c in AD)-187231)<1, '11/04確定'
assert abs(sum(AD[c].get('2026-11-03',0) for c in AD)-212735)<1, '11/03確定'
assert abs(sum(AD[c].get('2026-11-02',0) for c in AD)-216365)<1, '11/02確定'
assert abs(sum(AD[c].get('2026-11-01',0) for c in AD)-230113)<1, '11/01確定'
MAP.setdefault('ドアサイド収納ボックス','ドアサイド収納ボックス')   # 12/04 17:16 出稿・12/05 10:47 停止・売上0＝MAP に入れないと商品表から広告費が漏れる
MAP.setdefault('UV歯ブラシ除菌器','UV歯ブラシ除菌器')   # 11/12 再開・0個で停止＝売上がないので MAP に入れないと商品表から広告費が漏れる
ALLN=set(N1)|set(N3)|set(N7)|set(N30)|set(NC)
for _n,_c in MAP.items():   # 広告費はあるが売上0の商品（新規出稿直後など）も広告費を商品側に載せる
    if any(AD[_c].get(d,0) for d in D30): ALLN.add(_n)
ALLN.add('高見えレザーヘッドレストフック'); ALLN.add('コードレス毛玉クリーナー'); ALLN.add('UV歯ブラシ除菌器'); ALLN.add('クリアビューレインガードフィルム'); ALLN.add('姿勢サポートチェア'); ALLN.add('充電式ダブルミスト卓上加湿器'); ALLN.add('3WAY着る電気ブランケット'); ALLN.add('2WAYシートボックス')
pickle.dump(dict(D1=D1,D3=D3,D7=D7,D30=D30,CUM=CUM,NC=NC,DCC=DCC,QC=QC,KC=KC,ACCTC=ACCT(CUM),CATC=CAT(CUM),AC={n:A(CUM,n) for n in ALLN},STORE=STORE,GROSSD=GROSSD,IDX=IDX,
  N1=N1,N3=N3,N7=N7,N30=N30,DC1=DC1,DC7=DC7,DC30=DC30,Q1=Q1,Q3=Q3,Q7=Q7,Q30=Q30,
  K1=K1,K3=K3,K7=K7,K30=K30,COST=COST,PRICE=PRICE,MAP=MAP,
  A1={n:A(D1,n) for n in ALLN},A3={n:A(D3,n) for n in ALLN},A7={n:A(D7,n) for n in ALLN},A30={n:A(D30,n) for n in ALLN},
  CAT1=CAT(D1),CAT3=CAT(D3),CAT7=CAT(D7),CAT30=CAT(D30),
  ACCT1=ACCT(D1),ACCT3=ACCT(D3),ACCT7=ACCT(D7),ACCT30=ACCT(D30)),open('/tmp/rep1215w.pkl','wb'))
print('窓 D1',D1,'D3',D3[0],'D7',D7[0],'D30',D30[0],'-',D30[-1])
print('全店 実売 前日',f"{sum(N1.values()):,}",'3日',f"{sum(N3.values()):,}",'7日',f"{sum(N7.values()):,}",'30日',f"{sum(N30.values()):,}")
print('広告 前日',f"{ACCT(D1):,.0f}",'7日',f"{ACCT(D7):,.0f}",'30日',f"{ACCT(D30):,.0f}")
print('曜日指数', {k:round(v,1) for k,v in sorted(IDX.items(),key=lambda x:-x[1])})
