import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
def cut(a,b,new):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]); i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
rep('2026-12-22 更新・毎朝の報告で振り返る原因メモ','2026-12-23 15時 更新・いつでも振り返る原因メモ')
rep('<b>3つのパンチが重なりました。</b>お客さん1人を呼ぶ値段が上がり、そのぶん予算を減らし、その前から柱の商品が弱っていました。抜け出す道は「待ちながら、次の柱を作る」です。',
 '<b>長い目では、広告の値段と売れる商品の減り。</b>この3日（12/21〜23）は、その薄いもうけの上に、来た人が買わない日が重なりました。抜け出す道は「待ちながら、次の柱を作る」です。')
rep('<small>12/15〜21</small><span class="num">5.6万円</span>','<small>12/15〜22</small><span class="num">5.1万円</span>')
# 2つの時間の長さ
A='''<section class="band"><div class="wrap">
  <h2>原因は、長さで2つに分かれる</h2>
  <div class="three" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,20em),1fr));margin-top:16px">
    <div class="col real"><h3>夏から今まで（長い目）</h3><p class="kind">利益 1日 40.3万円 → 5.1万円</p>
      <div class="item"><p>1件売るのに使う広告費が <span class="num">2,294円 → 3,006円</span> に増えました。広告を見せる値段（CPM）が上がり、広告を押す人も減ったためです。もうかる商品も減り、広告費は1日 <span class="num">54万円 → 16万円</span> になりました。</p></div>
      <div class="item"><p>来た人の買う割合は、週で見ると下がっていません。</p></div></div>
    <div class="col open"><h3>この3日（12/21〜23）</h3><p class="kind">利益 3.3万円 → 1.6万円 → 今日は途中で赤字</p>
      <div class="item"><p>良かった土日が終わって平日に戻り、来た人が商品をカートに入れる割合が低い日が続きました。いちばん低かったのは <span class="num">12/23 の午前</span> です。12時からはふだんどおりに戻りました。</p></div>
      <div class="item"><p>カートに入れなかった理由は、分かっていません（未確認）。</p></div></div>
  </div>
</div></section>

<section class="band alt"><div class="wrap">
  <h2>全体の流れ</h2>
  <p class="sub">1件売るのに使う広告費 ＝ 広告費 ÷ 注文の数。これが1件の粗利に近づくほど、もうけが薄くなります。</p>
  <div class="scroll"><table class="stack">
    <thead><tr><th>時期（1日平均）</th><th>利益</th><th>注文</th><th>見せる値段（CPM）</th><th>1,000回で押す人</th><th>1人呼ぶ値段</th><th>押した100人の注文</th><th>1件売るのに使う広告費</th><th>1件の粗利</th></tr></thead>
    <tbody>
      <tr><td class="k">7月後半</td><td class="n" data-l="利益">40.3万円</td><td class="n" data-l="注文">237件</td><td class="n" data-l="CPM">2,511円</td><td class="n" data-l="1,000回で押す人">34.1人</td><td class="n" data-l="1人呼ぶ値段">74円</td><td class="n" data-l="押した100人の注文">3.21件</td><td class="n" data-l="1件売るのに使う広告費"><b>2,294円</b></td><td class="n" data-l="1件の粗利">3,994円</td></tr>
      <tr><td class="k">11/6〜12</td><td class="n" data-l="利益">12.0万円</td><td class="n" data-l="注文">86件</td><td class="n" data-l="CPM">2,411円</td><td class="n" data-l="1,000回で押す人">31.1人</td><td class="n" data-l="1人呼ぶ値段">78円</td><td class="n" data-l="押した100人の注文">3.41件</td><td class="n" data-l="1件売るのに使う広告費"><b>2,280円</b></td><td class="n" data-l="1件の粗利">3,680円</td></tr>
      <tr><td class="k">12/1〜13</td><td class="n" data-l="利益">6.9万円</td><td class="n" data-l="注文">67件</td><td class="n" data-l="CPM">2,756円</td><td class="n" data-l="1,000回で押す人">27.0人</td><td class="n" data-l="1人呼ぶ値段">102円</td><td class="n" data-l="押した100人の注文">3.64件</td><td class="n" data-l="1件売るのに使う広告費"><b>2,806円</b></td><td class="n" data-l="1件の粗利">3,840円</td></tr>
      <tr class="cur"><td class="k">12/15〜22</td><td class="n" data-l="利益">5.1万円</td><td class="n" data-l="注文">52件</td><td class="n" data-l="CPM">2,994円</td><td class="n" data-l="1,000回で押す人">28.1人</td><td class="n" data-l="1人呼ぶ値段">107円</td><td class="n" data-l="押した100人の注文">3.54件</td><td class="n" data-l="1件売るのに使う広告費"><b>3,006円</b></td><td class="n" data-l="1件の粗利">3,986円</td></tr>
    </tbody>
  </table></div>
  <div class="ifs" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,20em),1fr))">
    <div><small>夏から今まで：1件あたり</small><span class="num">+712円</span>CPM +463円、押す人の減り +508円、買う割合は良くなって −260円。CPM と押す人の減りが半分ずつです。</div>
    <div><small>11月上旬から今まで：1件あたり</small><span class="num">+726円</span>CPM +569円、押す人の減り +262円、買う割合 −105円。約8割が CPM です。</div>
    <div><small>夏から今まで：注文は1日</small><span class="num">−185件</span>うち 152件（約8割）は広告費を減らした分、33件は1件の広告費が増えた分です。</div>
  </div>
</div></section>

<section class="band"><div class="wrap">
  <h2>この3日（12/21〜23）に起きたこと</h2>
  <p class="sub">12/23 は15時ごろまでの途中の数字です。1日分がそろう 12/24 の朝に直します。</p>
  <div class="scroll"><table class="stack">
    <thead><tr><th>日</th><th>利益</th><th>注文</th><th>来た人</th><th>カートに入れた割合</th><th>来た100人の注文</th></tr></thead>
    <tbody>
      <tr><td class="k">先週の平日（1日平均）</td><td class="n" data-l="利益">3.9万円</td><td class="n" data-l="注文">50.5件</td><td class="n" data-l="来た人">1,798人</td><td class="n" data-l="カートに入れた割合">5.3%</td><td class="n" data-l="来た100人の注文">2.81件</td></tr>
      <tr><td class="k">先週末 12/19・20（1日平均）</td><td class="n" data-l="利益">10.1万円</td><td class="n" data-l="注文">65.5件</td><td class="n" data-l="来た人">1,938人</td><td class="n" data-l="カートに入れた割合">6.0%</td><td class="n" data-l="来た100人の注文">3.38件</td></tr>
      <tr><td class="k">12/21（月）</td><td class="n" data-l="利益">3.3万円</td><td class="n" data-l="注文">48件</td><td class="n" data-l="来た人">1,651人</td><td class="n" data-l="カートに入れた割合">5.2%</td><td class="n" data-l="来た100人の注文">2.91件</td></tr>
      <tr><td class="k">12/22（火）</td><td class="n" data-l="利益">1.6万円</td><td class="n" data-l="注文">35件</td><td class="n" data-l="来た人">1,415人</td><td class="n" data-l="カートに入れた割合">4.8%</td><td class="n" data-l="来た100人の注文">2.47件</td></tr>
      <tr class="cur"><td class="k">12/23（水）0〜11時台</td><td class="n" data-l="利益" rowspan="1">途中</td><td class="n" data-l="注文">9件</td><td class="n" data-l="来た人">594人</td><td class="n" data-l="カートに入れた割合"><b>3.4%</b></td><td class="n" data-l="来た100人の注文">1.52件</td></tr>
      <tr><td class="k">12/23（水）12〜14時台</td><td class="n" data-l="利益">途中</td><td class="n" data-l="注文">10件</td><td class="n" data-l="来た人">215人</td><td class="n" data-l="カートに入れた割合">6.5%</td><td class="n" data-l="来た100人の注文">4.65件</td></tr>
    </tbody>
  </table></div>
  <p class="note">12/23 の利益は、14:34 までで約 −1.2万円（18件・全部1個買い）。</p>
  <div class="three" style="margin-top:24px">
    <div class="col real"><h3>1. 良かった土日が終わった</h3><p class="kind">「急に落ちた」ように見えた分</p>
      <div class="item"><p>先週末と比べると、利益は1日 <span class="num">約 −7.7万円</span>。先週の平日と比べると <span class="num">約 −1.5万円</span> です。急な落ち込みに見えた分の多くは、平日に戻った分でした。</p></div></div>
    <div class="col real"><h3>2. もうけが薄いまま</h3><p class="kind">長い目の原因が、そのまま効いている</p>
      <div class="item"><p>先週の平日からの −1.5万円のうち、いちばん大きいのは広告の値段です（来た1人あたりの広告費 88円 → 95円で <span class="num">−1.2万円</span>）。来た人の減りと買う割合の低さが、残りの減りです。</p></div></div>
    <div class="col real"><h3>3. 来た人がカートに入れなかった</h3><p class="kind">12/23 の午前がいちばん低い</p>
      <div class="item"><p>12/23 の午前は、ふだんの平日なら35人がカートに入れるところ <span class="num">20人</span>。偶然では起きにくい少なさです。カートに入れたあとの買う割合は、ふだんと同じ約5割でした。</p></div></div>
  </div>
  <div class="ruled" style="margin-top:22px">
    <div><b>売れなかった商品（12/21〜23 の昼まで）</b><span>伸縮ガラスクリーナー、ワイド水切りワイパー、W固定スマホ車載ホルダー、クリアビューレインガードフィルム v2、高見えレザードアポケット v2、快適マジックインソール v4-2、カタログ全部（テスト）。見込み 51件に対して 32件。</span></div>
    <div><b>ふつうに売れた商品</b><span>油膜除去＆撥水ガラスクリーナー、ソーラー充電式トランクセンサーライト、4-in-1マルチクリーナー、ナノガラス脱毛パッド、スマートノーズEMS美顔器 v2。</span></div>
    <div><b>このあとどうなりやすいか</b><span>7月からの同じくらいの落ち込みは4回。3回は、次の3日でふだん並みに戻りました（4回だけの実績です）。</span></div>
  </div>
</div></section>

'''
rep('''<section class="band"><div class="wrap">
  <h2>原因は3つのパンチ</h2>''',A+'''<section class="band alt"><div class="wrap">
  <h2>11月からの減りを分けると、3つのパンチ</h2>''')
rep('待たなくてよい分です。12/23 の朝から、黒字の商品を戻す一覧を出します。','待たなくてよい分です。毎朝の一覧で、倍率が取れている商品から戻します。')
rep('''<section class="band alt"><div class="wrap">
  <h2>生き死には''','''<section class="band"><div class="wrap">
  <h2>生き死には''')
# 利益の式 → どこまで戻るか
cut('''<section class="band"><div class="wrap">
  <h2>利益の式</h2>''','''<section class="band alt"><div class="wrap">
  <h2>原因ではないもの</h2>''','''<section class="band alt"><div class="wrap">
  <h2>どこまで戻るか</h2>
  <p class="sub">CPM が下がるだけなら1日 8〜11万円まで。9月の15〜18万円には、新しい当たりが要ります。</p>
  <div class="ifs">
    <div><small>CPM が11月下旬の水準に戻ったら</small><span class="num">約8.5万円/日</span>ほかは今のまま</div>
    <div><small>CPM が11月上旬の水準に戻ったら</small><span class="num">約10〜11万円/日</span>ほかは今のまま</div>
    <div><small>当たりの新商品が1本出たら</small><span class="num">+1.7〜2.9万円/日</span>最初の1〜2週の実績</div>
  </div>
  <p class="note">金額は計算上の目安です。CPM は、同じ広告どうしで比べると 12/16 が山でした（11/18〜24 を100として 123 → 12/22 は 105）。海外の1社の集計では、去年の CPM は 12/15 の週の 9.63ドルから 12/29 の週は 4.93ドルに下がっています。Meta 自身は「年末のあとが安いと決めつけないこと」と書いていて、保証はありません。</p>
</div></section>

''')
rep('''<section class="band alt"><div class="wrap">
  <h2>原因ではないもの</h2>''','''<section class="band"><div class="wrap">
  <h2>原因ではないもの</h2>''')
rep('<div><b>来た人が買わなくなった</b><span>平日どうしで 2.87% → 2.82%。ほぼ同じ。美容の2商品の若い人だけは落ちた。</span></div>',
 '<div><b>買う割合がずっと下がり続けている</b><span>押した100人の注文は 3.4件（11月上旬）→ 3.5件（12/15〜22）で同じ。低いのはこの3日と、12/16 からの美容の2商品だけ。</span></div>')
rep('<div><b>この2日（12/21・22）で急に壊れた</b><span>12月のふつうの平日。良かったのは土日のほう。</span></div>',
 '<div><b>ページや決済の故障</b><span>iPhone の実機で、広告からカート、決済の手前まで進めた。在庫・値段・ページの設定も変わりなし。</span></div>\n    <div><b>12/23 だけ広告が高かった</b><span>朝の1人呼ぶ値段は 112円（12/22）→ 101円。むしろ下がっていた。</span></div>')
rep('<b>届く相手が変わった</b><span>年代・性別・配置の割合は同じ。</span>','<b>届く相手が変わった</b><span>年代・性別・配置の割合は、土日もこの3日もほぼ同じ。</span>')
rep('''<section class="band"><div class="wrap">
  <h2>毎日の上下は、別の話</h2>''','''<section class="band alt"><div class="wrap">
  <h2>毎日の上下は、別の話</h2>''')
rep('<div class="item"><b>12/22 の 11〜14時台に3件しか売れなかった理由</b><p>広告はふだんどおり人を呼んでいました。</p></div>',
 '<div class="item"><b>12/22 の 11〜14時台と、12/23 の午前に売れなかった理由</b><p>広告はふだんどおり人を呼び、ページも動いていました。どちらも、そのあとふだんの売れ方に戻っています。</p></div>')
rep('<div class="item"><b>iPhone からの注文が少ないこと</b><p>12/23 の朝に1日分で見ます。</p></div>',
 '<div class="item"><b>美容の2商品のカートが 12/16 から減ったこと</b><p>モールのセールと時期が重なります。セールが終わったあとの 12/28 に見分けます。</p></div>')
rep('''<section class="band alt"><div class="wrap">
  <h2>打ち手（大きい順）</h2>''','''<section class="band"><div class="wrap">
  <h2>打ち手（大きい順）</h2>
  <p class="sub">この3日が悪かったからといって、全体の予算は下げず、黒字の商品も止めません。長い目の原因に効く手を続けます。</p>''')
rep('1人呼ぶ値段の3日平均が 95円以下。7日の倍率 1.5 以上の商品を2割ずつ、合計20万円/日まで','1人呼ぶ値段の3日平均が 95円以下で、カートに入れる割合も5%台。両方そろったら、7日の倍率 1.5 以上の商品を2割ずつ、合計20万円/日まで')
rep('商品ごとの線（インソール 123円、ドアポケット 180円、スピン 約230円以下）','1人呼ぶ値段の線（快適マジックインソール 123円、高見えレザードアポケット 180円以下）')
rep('''<section class="band"><div class="wrap">
  <h2>抜けたかを見分ける日</h2>''','''<section class="band alt"><div class="wrap">
  <h2>抜けたかを見分ける日</h2>''')
rep('    <div><b>12/25 朝</b>','    <div><b>12/24 朝</b>12/23 の1日分で、カートに入れる割合が 5%前後ならたまたま、4%未満なら本当に落ちたとして商品ごとに直す</div>\n    <div><b>12/25 朝</b>')
rep('<div><b>12/26〜</b>CPM が下がったか。下がれば2割ずつ上げる</div>','<div><b>12/26〜</b>CPM とカートに入れる割合が戻ったか。両方戻れば2割ずつ上げる</div>\n    <div><b>12/27 朝</b>伸縮ガラスクリーナーと快適マジックインソールの、残した広告の判定</div>')
rep('「1人呼ぶ値段」は広告費 ÷ リンクのクリック数、「倍率」は粗利 ÷ 広告費。','「1人呼ぶ値段」は広告費 ÷ リンクのクリック数、「倍率」は粗利 ÷ 広告費。利益は、決済の手数料を引く前です。')
s=s.replace(' rowspan="1"','')
i=s.index('<meta name="claude:search"'); j=s.index('>',i)+1
s=s[:i]+'<meta name="claude:search" content="ネットショップの利益が落ちた理由を1枚で振り返る診断ページ。夏から今までの全体の流れ（CPM・押す人・買う割合・1件売るのに使う広告費の表）、12月21〜23日の3日に起きたこと、3つのパンチ、商品ごとの呼ぶ値段の上限の棒グラフ、原因ではないもの、打ち手の順番、見分ける日付。原因メモ・不調の振り返り。2026年12月23日時点。">'+s[j:]
open(p,'w',encoding='utf-8').write(s)
