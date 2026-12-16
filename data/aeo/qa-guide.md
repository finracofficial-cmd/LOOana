# LOOTY「質問に答える記事（AEO）」毎日5本の手順（2026-12-16 ユーザー依頼「毎日5本投稿する仕組にして」）

この手順は、毎日決まった時刻に立ち上がる作業用のセッションが読む。ユーザーは記事の作成と公開まで許可している。
**書き込んでよいのは「その日の新しい記事の作成（articleCreate）」と「その日に自分が作った記事の直し（articleUpdate）」だけ。**
商品・テーマ・広告・既存の記事・ほかの設定には一切触らない。git に push しない。

## 0. 接続先
- Shopify の store_info（または get-shop-info）で domain が looty-japan.com であることを確かめる。違えば何も取らず、何も書かずに止めて報告する。switch-shop は使わない。

## 1. 今日の5本の商品を選ぶ
1. 既存の記事を読む（題と handle と tags）:
   `{ blog(id: "gid://shopify/Blog/102255919346") { articles(first: 100) { nodes { title handle tags } pageInfo { hasNextPage endCursor } } } }`（hasNextPage が true なら after で続きを取る）
2. 直近30日に売れた商品を数える（ShopifyQL）:
   `FROM sales SHOW net_items_sold GROUP BY product_title SINCE -30d UNTIL -1d ORDER BY net_items_sold DESC LIMIT 25`
   - 「VIP特典」「優先配送」は商品ではないので外す。商品の handle は `products(first: 5, query: "title:*<【】と LOOTY を除いた名前>*") { nodes { title handle status totalInventory } }` で引く
3. 選び方: 売れた上位から、**タグ aeo-qa の記事がまだ少ない商品**を優先して5商品（1日に同じ商品は1本まで）。在庫が0・ACTIVE でない商品は外す。季節（12〜2月なら冬・年末の掃除・結露・帰省の運転・寒さ）に合う悩みがある商品を先にする。
4. 優先する悩みの例（まだ記事が無ければ）: 冬の朝の内窓のくもり（伸縮ガラスクリーナー）・洗車後の水滴（ワイド水切りワイパー）・雨の日のミラーの見えにくさ（クリアビューレインガードフィルム）・西日と対向車のまぶしさ（2WAY防眩サンバイザー）・スマホホルダーが落ちる（W固定スマホ車載ホルダー／360°マルチクリップ車載スマホホルダー）・年末の車内掃除（4-in-1マルチクリーナー）・ドアを隣の車に当てない（マグネットドアクッション）・拭き跡が残る（クリア仕上げガラスクロス）・ドアポケットが散らかる（高見えレザードアポケット）・立ち仕事の足の疲れ（快適マジックインソール）

## 2. 商品ごとに「事実の元」を作る
- `productByIdentifier(identifier: {handle: "<handle>"}) { id title handle status totalInventory description variants(first: 20) { nodes { title price } } media(first: 5) { nodes { preview { image { url } } } } }`
- 事実の元テキスト ＝ description ＋「カラー/種類: バリエーション名を・でつないだもの」＋「価格: 価格」。これをファイル（source_<handle>.txt）に保存する。
- **記事に書く商品の事実は、この元の文にあることだけ。** 元の文の宣伝の言葉（No.1・累計・一生モノ・限定セール・年間◯円の試算・ブランドだから安心 など）は使わない。

## 3. 記事の中身（spec.json）を書く
形は `data/aeo/example-spec-winter-fog.json` と同じ。
- question: お客さんが AI や検索に打つ質問の形。12〜48字・「？」で終わる。既存の題と重ならない悩みを選ぶ（「〜のはなぜ？」「〜するには？」「〜の対策は？」）
- handle: 英小文字・数字・ハイフン、最後は -qa（例 car-inner-window-fog-winter-qa）
- answer: 3〜4文。**質問への答えを先に言い切る。商品名・LOOTY は出さない**
- why_title / why: 原因（2〜3段落・一般的に知られていることだけ。数字や効き目の言い切りを作らない）
- free_title / steps_free: 道具なしでできること 3〜6個
- caution: 車の操作・体のこと・電気のことに触れたら、取扱説明書や専門家に確かめる一文
- product_title / product_intro: 「それでも残るなら」で LOOTY の商品を選択肢の1つとして紹介（2段落まで）
- facts: [項目, 書く値, 元の文からそのまま写した引用] を2〜6個。**引用は元の文に一字一句ある部分**（スクリプトが確かめる）
- product_how: （任意）使い方 [見出し, 説明, 元の文の引用]
- faq: 3つ。悩みについての質問を中心に。送料・返品・届く日数の質問は書かない
- price: 「3,980円（税込・全国送料無料）」の形（バリエーションの価格どおり）
- seo_title（60字まで・「｜LOOTY」で終える）・seo_desc（120字まで）・summary（160字まで）
- image: **（必須・2026-12-16 ユーザー「画像いれなきゃ意味がない」）** {"url": 商品画像の URL（cdn.shopify.com・?v= まで）, "alt": "LOOTY <商品名>"}。商品の media から動画のサムネイルを除いた候補を4枚ずつ `&width=480` で落とし（4枚ごとに20秒あける）、`montage -label '%t' a.png b.png c.png d.png -tile 4x1 -geometry 400x400+6+6 sheet.jpg` で1枚にまとめて目で見る（Python の PIL はこの環境では動かない）。No.1・累計・満足度・値段・％OFF・年間の試算・ランキング・レビュー・使用前/使用後の文字が入っている画像は使わない。記事の悩みに合う場面（車内・取り付け方など）を選ぶ。合うものが無ければ次の4枚を見る。それでも無ければ、その商品は今日は書かず別の商品にする（画像なしでは qa_build.py が止まる）
- 使わない言葉（スクリプトが止める）: No.1・累計・顧客満足・一生モノ・限定・セール・本日終了・在庫限り・最安・最強・絶対・必ず・100%・全車種対応・治る・治療・痩せ・レビュー・口コミ・★ など
- 5本は、それぞれ違う悩み・違う書き出しにする。題と商品名だけを入れ替えた同じ型の文は書かない

## 4. 組み立てと確かめ
```
python3 -I scripts/aeo/qa_build.py <spec.json> <source_<handle>.txt> <existing.json> <outdir>
```
- existing.json ＝ 1 で取った既存記事の [{"title","handle"}]。**その日に作った記事も足してから次の1本を組む**（同じ日の重なりも止める）
- 止まったら直してもう一度。通るまで公開しない

## 5. 公開
```
mutation($article: ArticleCreateInput!) { articleCreate(article: $article) { article { id handle title isPublished publishedAt blog { handle } } userErrors { field message code } } }
```
- 変数は qa_build.py が書いた vars_<handle>.json をそのまま渡す。userErrors が空であることを確かめる

## 6. 公開後の確かめ
- 作った記事を読み直す: `{ nodes(ids: [...]) { ... on Article { handle title summary tags isPublished body author { name } blog { handle } metafields(first: 5, namespace: "global") { nodes { key value } } } } }` を created.json に保存（{"nodes": [...]} の形）
- `python3 -I scripts/aeo/qa_verify.py <outdir> created.json` で、登録の中身と公開ページ（HTTP 200・本文の文が出ている）を確かめる。公開ページは1本ずつ5秒あけて開く（お店の接続確認で止められないように）
- NG があれば、その日に自分が作った記事だけ articleUpdate で直す

## 7. 最後の報告（短く）
- 公開した本数・題・URL・確かめの結果。止めた・作れなかった記事があれば理由
- 商品名は Shopify の商品名から【…】と「LOOTY」を除いたフルネームで書く
