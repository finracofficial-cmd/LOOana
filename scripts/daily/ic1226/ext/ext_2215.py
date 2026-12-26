# -*- coding: utf-8 -*-
"""12/26 22時台 ユーザー「外的環境からも分析して。なんかこれ内的環境のせいじゃないよな？」
0〜21時台どうし。ふだん＝12/01〜12/25。ShopifyQL sessions（utm_medium × referrer_source・session_region）と sales（new_or_returning_customer）の結果を写した数字（転記）"""
import math
le=lambda k,m: sum(math.exp(-m)*m**i/math.factorial(i) for i in range(k+1))
out=[]
def show(n,T,B):
    v=sum(t[0] for t in T); c=sum(t[1] for t in T); b=sum(t[2] for t in T)
    ec=sum(t[0]*q[1]/q[0] for t,q in zip(T,B)); eb=sum(t[0]*q[2]/q[0] for t,q in zip(T,B))
    out.append(f"{n}｜{v}人｜カート {c} ↔ 見込み {ec:.1f}（×{c/ec:.2f}・この数以下 {le(c,ec):.1%}）｜買った {b} ↔ {eb:.1f}（×{b/eb:.2f}・{le(b,eb):.1%}）")
paid=[((1219,52,27),(31794,2071,1079)),((150,4,1),(5791,275,128)),((16,1,0),(379,25,8))]
non=[((117,1,1),(3406,80,43)),((30,3,3),(744,60,36)),((20,1,0),(535,16,11)),((9,2,0),(162,10,3)),((8,0,0),(80,3,7)),((2,1,1),(58,11,8))]
show('広告から来た人',*zip(*paid)); show('広告以外（検索・直接・メール・SNS）',*zip(*non)); show('うち検索・SNS・メール（直接を除く）',*zip(*non[1:]))
R={'Tokyo':((153,2,1),(4762,305,165)),'Osaka':((142,5,1),(3674,249,128)),'Aichi':((123,3,1),(2377,131,73)),'Kanagawa':((88,4,3),(2354,140,82)),'Fukuoka':((74,1,0),(1696,101,59)),'Saitama':((71,3,0),(1995,123,66)),'Chiba':((54,3,3),(1477,78,50)),'Hyogo':((44,5,1),(1130,68,41)),'Hokkaido':((38,1,1),(1175,74,29)),'Hiroshima':((37,2,2),(735,44,26)),'Shizuoka':((37,4,1),(934,53,29)),'Ibaraki':((26,1,1),(531,28,16)),'Gifu':((24,3,1),(430,31,16)),'Gunma':((21,0,0),(578,43,21)),'Kyoto':((19,0,0),(678,48,25)),'Niigata':((19,0,0),(449,18,11)),'Ehime':((16,0,0),(251,24,12)),'Tochigi':((15,1,1),(542,29,16)),'Okayama':((15,1,1),(475,30,18)),'Mie':((13,1,1),(379,22,11)),'Fukushima':((13,2,0),(325,21,12)),'Iwate':((13,1,1),(178,12,7)),'Toyama':((13,0,0),(208,9,4)),'Miyagi':((13,1,1),(432,20,11)),'Nagano':((13,0,0),(503,38,17)),'Miyazaki':((12,0,0),(180,15,7)),'Shiga':((11,1,0),(329,20,8)),'Nagasaki':((11,0,0),(252,15,9)),'Ishikawa':((10,1,1),(217,18,6)),'Kumamoto':((10,0,0),(401,32,11)),'Kagoshima':((10,0,0),(268,16,9)),'Nara':((9,1,0),(286,24,12)),'Fukui':((8,0,0),(192,11,7)),'Tottori':((8,0,0),(86,3,1)),'Aomori':((8,1,0),(181,9,2)),'Wakayama':((8,1,1),(161,9,4)),'Okinawa':((8,0,0),(294,14,4)),'Akita':((8,0,0),(147,9,6)),'Kagawa':((7,0,0),(211,10,6)),'Yamaguchi':((7,2,1),(201,11,5)),'Saga':((6,0,0),(164,8,3)),'Oita':((6,0,0),(238,15,4)),'Shimane':((6,1,0),(156,10,7)),'Yamanashi':((4,0,0),(196,16,11)),'Kochi':((3,0,0),(125,7,4)),'Tokushima':((2,0,0),(150,11,5))}
kanto=['Tokyo','Kanagawa','Saitama','Chiba','Ibaraki','Gunma','Tochigi']
snow=['Hokkaido','Aomori','Akita','Iwate','Miyagi','Fukushima','Niigata','Toyama','Ishikawa','Fukui','Nagano','Tottori','Shimane','Hiroshima','Okayama','Yamaguchi']
kinki=['Osaka','Hyogo','Kyoto','Shiga','Nara','Wakayama']; tokai=['Aichi','Gifu','Mie','Shizuoka','Yamanashi']
rest=[k for k in R if k not in kanto+snow+kinki+tokai]
for n,g in (('関東7都県（平地でも雪や雨の予報）',kanto),('大雪の注意が出ていた北海道・東北・北陸・長野・中国地方',snow),('近畿',kinki),('東海・山梨',tokai),('四国・九州・沖縄',rest)):
    show(n,[R[k][0] for k in g],[R[k][1] for k in g])
show('地域が分からない人',[(279,13,9)],[(8503,512,243)])
new=41+42+38+34+50+51+41+24+33+34+46; ret=7+6+8+4+10+12+5+6+3+8+8
out.append(f"前にも買った人の注文: 12/15〜25 {ret}/{new+ret}＝{ret/(new+ret):.1%} ｜今日 2/35 ↔ 見込み {35*ret/(new+ret):.1f}（この数以下 {le(2,35*ret/(new+ret)):.0%}）")
open('scripts/daily/ic1226/ext/ext_2215.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
