# 12/23 16時台: ルールのページに「見る数字」と「いまの広告ごとの方針（12/22 まで）」を足し、古い分け方（12/10）と日付を直す
import re
P='/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/rules/index.html'
s=open(P,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
rep('儲けの式、倍率の線、広告セットを5つに分ける流れ、予算の基準','儲けの式、倍率の線、見る数字と見ない数字、広告ごとの方針の表、予算の基準')
rep('夏から落ちたのは<b>押す人の数</b>。','夏から悪くなったのは<b>見せる値段の上がりと、押す人の減り</b>。')
rep('<div class="big">2,717円</div>','<div class="big">3,006円</div>')
rep('<div class="big">24.6人</div>','<div class="big">28.4人</div>')
assert s.count('<div class="big">110円</div>')==2; s=s.replace('<div class="big">110円</div>','<div class="big">106円</div>')
rep('<div class="big">144円</div>','<div class="big">141円</div>')
rep('<div class="big">1.31</div>','<div class="big">1.33</div>'); rep('12/10 の1日</em>','12/16〜22 の7日</em>')
rep('残る粗利はいまのほうが多い。差は押す人。','残る粗利はいまのほうが多い。差は見せる値段（2,506円 → 3,006円）と押す人。')
rep('いま＝店の直近7日（12/04〜10）','いま＝店の直近7日（12/16〜22）'); rep("[1.39,'いま 1.39','now']","[1.33,'いま 1.33','now']")
# 5つに分ける → 見る数字＋方針の表
i=s.index('<section class="band alt"><div class="wrap">\n  <h2>広告セットを5つに分ける'); j=s.index('<section class="band"><div class="wrap grid2">\n  <div>\n    <h2>予算の基準</h2>')
rows=[('伸ばす','c1',[
 ('油膜除去＆撥水ガラスクリーナー','1.85','140円','208円','押す人はふつう・来た人がとてもよく買う。12/24 の朝、前日も 1.5 以上なら2割上げる。7日判定 12/25'),
 ('ソーラー充電式トランクセンサーライト','1.87','88円','131円','安く呼べている。7日判定 12/25。条件がそろえば2割ずつ上げる'),
 ('W固定スマホ車載ホルダー 主／-sab','1.52','90円／86円','106円／83円','7日は良いが 12/22 は注文0。12/24 の朝に、上げる前へ戻すかを決める。動画は足さない'),
 ('カタログ全部（テスト）','1.75','71円','81円','止めた商品まで拾って売れている。いまのまま')]),
 ('呼ぶ値段を下げる','c3',[
 ('高見えレザードアポケット v2','1.62','233円','313円','よく買われるが、呼ぶ値段が店でいちばん高い。新しい動画 C を試し中。180円以下で続け・220円超で負け（12/29）'),
 ('快適マジックインソール v4-2','1.43','147円','138円','自分の広告の注文だけなら約1.0。広告 D だけで試し中。123円以下で続け（12/27）'),
 ('伸縮ガラスクリーナー 主／sabu','1.16','124円／115円','130円／107円','動画の疲れと相場。主は広告 C だけで試し中（12/27）。負けたら新しい動画')]),
 ('そのまま保つ','c2',[
 ('クリアビューレインガードフィルム v2 コピー','1.40','124円','169円','7日判定 12/26 まで触らない'),
 ('4-in-1マルチクリーナー','1.39','89円','92円','呼ぶ値段が上限すれすれ。上げない'),
 ('スマートノーズEMS美顔器 v2','1.33','88円','116円','呼ぶ値段は良い。12/16 から来た人が買わなくなった。動画では直らない。セールのあと（12/26・12/28）に戻るかを見る')]),
 ('縮める候補','c4',[
 ('ナノガラス脱毛パッド２／冬テスト','1.21','79円／144円','92円／132円','美顔器と同じで、来た人が買わなくなった。前日も7日も 1.25 未満なら2割下げる'),
 ('ワイド水切りワイパー','1.16','118円','126円','呼ぶ値段が上限すれすれ。前日も7日も 1.25 未満なら2割下げる')])]
t=''.join(f'<tbody class="grp"><tr><th colspan="5"><span class="chip {c}">{n}</span></th></tr>'+''.join(f'<tr><td><b>{a}</b></td><td class="num">{b}</td><td class="num">{d}</td><td class="num">{e}</td><td>{f}</td></tr>' for a,b,d,e,f in L)+'</tbody>' for n,c,L in rows)
new='''<section class="band alt"><div class="wrap">
  <h2>見る数字は3つだけ</h2>
  <p class="sub">広告セットを7日ずつ区切って、今週の数字が次の週の倍率をどれだけ当てるかを確かめた（11/04〜12/22・73組）。1つでよく当たる数字は無かった。いちばん続いて、少し当たったのは「1人呼ぶ値段」。</p>
  <div class="scroll"><table class="stack">
    <thead><tr><th>数字</th><th>使い道</th><th>線</th><th>いつ信じてよいか</th></tr></thead>
    <tbody>
    <tr><td><b>倍率</b>（粗利 ÷ 広告費）</td><td>予算を決める。これだけで決める</td><td>1.25 と 1.5</td><td>7日・その商品の全部の注文で</td></tr>
    <tr><td><b>1人呼ぶ値段</b></td><td>動画の合否を早く決める</td><td>その広告の上限（来た1人から残る粗利 ÷ 1.25）以下</td><td>約150クリック（±16%）。次の週もほぼ同じ値段が続く</td></tr>
    <tr><td><b>来た100人の注文</b></td><td>商品の合否を決める</td><td>呼ぶ値段しだい: 80円なら 2.6件・100円 3.3件・150円 4.9件・230円 7.6件で倍率 1.25</td><td>注文 20件から（それでも ±22%）。次の週は大きく動く</td></tr>
    </tbody></table></div>
  <p class="note">CPM・クリック率・3秒まで見た割合・見た人が押す割合・カートに入れる割合は「どこで落ちたか」を探すときだけ見る。1週間の倍率が 1.5 以上だった広告のクリック率は 1.5〜4.6%、カートに入れる割合は 4.3〜13.2% とばらばら＝高ければ成功という線は無い。例外は新しい広告の「見た人が押す 8%」。</p>
  <p class="note">いちばん良い広告だけに集めない: 1週間の倍率が 1.5 以上だった広告の次の週は 1.18、1.25〜1.5 だった広告は 1.30（印つきの注文だけ）。注文が1週間 20〜30件では ±20% ぶれるため。</p>
</div></section>

<section class="band"><div class="wrap">
  <h2>いまの広告ごとの方針（12/22 まで）</h2>
  <p class="sub">倍率は商品の7日（12/16〜22・全部の注文。カタログだけは印つきの注文）。上限は、来た1人から残る粗利（12/09〜22）から出した「倍率 1.25 になる呼ぶ値段」。</p>
  <div class="scroll"><table class="stack plan"><thead><tr><th>広告</th><th>倍率</th><th>1人呼ぶ値段</th><th>上限</th><th>いまの状態とやること</th></tr></thead>'''+t+'''</table></div>
  <p class="note">予算を実際に動かすのは、下の「予算の基準」に当たった朝だけ。</p>
</div></section>

'''
s=s[:i]+new+s[j:]
rep('.note{font-size:13px;color:var(--mute);margin-top:10px}','.note{font-size:13px;color:var(--mute);margin-top:10px}\n.chip{display:inline-block;border-left:6px solid;border-radius:6px;padding:4px 12px;font-size:15px;font-weight:800;color:var(--ink)}\n.plan td.num{white-space:nowrap}.grp th{border-bottom:0;padding-top:18px}')
rep('</style>','@media(max-width:600px){.stack thead{display:none}.stack tr{display:grid;padding-block:8px;border-bottom:1px solid var(--line)}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:8em}.stack td::before{content:attr(data-l);float:inline-start;width:7.5em;margin-inline-start:-8em;color:var(--mute)}.grp tr:first-child{border:0}}\n</style>')
rep('<div class="ruler" id="ruler"></div>','<div class="ruler" id="ruler"></div>')
# 新商品
rep('<tr><td>来た100人で5〜6個売れる（残る粗利 170円以上）</td><td>いまの新しい広告は1人 約136円</td></tr>','<tr><td>見た人が押す 8% 以上 <b>と</b> 来た100人で5個以上（残る粗利 170円以上）の両方</td><td>37本で確かめた: 押される・買われる 1.93／押される・買われない 1.15（冬物5本は全部ここ）</td></tr>')
rep('<tr><td><b>1人呼ぶ値段の3日平均が 95円以下になったら増やす</b>（7日 1.5 以上の商品を2割ずつ・合計 20万円まで）</td>','<tr><td><b>1人呼ぶ値段の3日平均が 95円以下、かつカートに入れる割合が 5% 台に戻ったら増やす</b>（7日 1.5 以上の商品を2割ずつ・合計 20万円まで）</td>')
# いまの形・判定日
rep('弱いほうの広告を止めて1本に寄せた3つ＝伸縮ガラスクリーナー（主）は C だけ・快適マジックインソール v4-2 は D だけ・電動スピンスクラバーは B だけ。','弱いほうの広告を止めて1本に寄せた2つ＝伸縮ガラスクリーナー（主）は C だけ・快適マジックインソール v4-2 は D だけ。電動スピンスクラバーとホットビューラーは 12/23 に停止。')
rep('油膜除去＆撥水ガラスクリーナー 7日・ホットビューラーを続けるか</div>','油膜除去＆撥水ガラスクリーナー 7日</div>')
rep('<b>12/26</b>電動スピンスクラバー 広告B＝1人 150円以下で続け・189円を超えていたら終わり・間はもう2日。クリアビュー','<b>12/26</b>クリアビュー')
# スマホの見出しラベル
rep("<script>\n{","<script>\nfor(const t of document.querySelectorAll('.stack')){const h=[...t.tHead.rows[0].cells].map(c=>c.textContent);for(const r of t.querySelectorAll('tbody tr'))[...r.cells].forEach((c,i)=>{if(c.tagName==='TD')c.dataset.l=h[i]})}\n{")
open(P,'w',encoding='utf-8').write(s); print(len(s))
