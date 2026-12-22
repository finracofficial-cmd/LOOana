# 検算: 「ほかの広告」を、11/2〜22 と 12/8〜21 の両方に出ていたキャンペーンだけにしても同じか
import io, contextlib, collections
src=open('why_glass_1222.py',encoding='utf-8').read().split("P('■ ①")[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
sn=collections.Counter(); so=collections.Counter()
for r in nov: sn[r['adcampaign_name']]+=F(r['cost'])
for r in ot: so[r['adcampaign_name']]+=F(r['cost'])
both=[c for c in sn if c in so and sn[c]>20000 and so[c]>10000]; out=['検算: 両方の期間に出ていた広告だけ（'+'・'.join(both)+'）']
def ln(nm,a,b):
    c=[]
    for num in (0,2):
        ib=sum(v[1] for v in b.values()); A=sum(v[num] for v in a.values())/sum(v[1] for v in a.values()); B=sum(v[num] for v in b.values())/ib; e=sum(b[k][1]/ib*(a[k][num]/a[k][1]) for k in b if a.get(k) and a[k][1]); c.append((A,B,e/A,B/e))
    out.append(f"  {nm}: 見せる値段 ×{c[0][1]/c[0][0]:.2f}（同じ相手の中 ×{c[0][3]:.2f}）・押す割合 ×{c[1][1]/c[1][0]:.2f}（同じ相手の中 ×{c[1][3]:.2f}）")
ln('合計',seg(nov,lambda r:r['adcampaign_name'] in both),seg(ot,lambda r:r['adcampaign_name'] in both))
for c in both: ln(c,seg(nov,lambda r:r['adcampaign_name']==c),seg(ot,lambda r:r['adcampaign_name']==c))
s7=[('16842',15274),('19354',12762),('25665',1263),('21825',-12849),('19929',19571),('22932',12972),('17365',-11381)]
sp=sum(int(a) for a,_ in s7); pr=sum(b for _,b in s7); out.append(f"7日（12/15〜12/21）: 広告費 {sp:,}・利益 {pr:+,}・倍率 {1+pr/sp:.2f}")
open('check_same_1222.txt','w',encoding='utf-8').write('\n'.join(out)+'\n'); print('\n'.join(out))
