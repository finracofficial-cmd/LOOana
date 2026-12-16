# -*- coding: utf-8 -*-
"""AEO 用「質問に答える記事」を1本ずつ組み立てて、決まりに合うか確かめ、articleCreate の変数を作る（2026-12-16）。
使い方: python3 -I qa_build.py <spec.json> <source.txt> <existing_titles.json> <outdir>
  spec.json          … 記事の中身（形は data/aeo/qa-guide.md）
  source.txt         … その商品の事実の元（商品説明＋公開ページの本文をテキストにしたもの）
  existing_titles.json … ブログの既存記事 [{"title":..., "handle":...}, ...]
  outdir             … vars_<handle>.json と draft_<handle>.html を書く
決まりに合わなければ AssertionError で止まる（止まったら直してからもう一度）。"""
import json, re, sys, os, html, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TPL = open(f'{ROOT}/data/lp/blog-360-multi-clip-car-phone-holder-2026-11-16.html', encoding='utf-8').read()
CSS = re.search(r'<style>.*?</style>', TPL, re.S).group(0)
BLOG = 'gid://shopify/Blog/102255919346'

BAN = ['4.9', 'No.1', 'No1', 'ナンバーワン', '15万', '累計', '顧客満足', '一生モノ', 'ブランドだから安心', '年間',
       '限定', '在庫限り', '残りわずか', '本日終了', 'セール', '％OFF', '%OFF', '最安', '最強', '奇跡', '完璧',
       '絶対', '必ず', '100%', '100％', '全車種対応', '全車種に対応', '治る', '治療', '痩せ', '若返', 'シミが消', '効果抜群',
       'レビュー', '口コミ', '星5', '★']

def norm(s):
    s = unicodedata.normalize('NFKC', html.unescape(s))
    return re.sub(r'\s+', '', s)

def bigrams(s):
    s = norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)}

def sim(a, b):
    A, B = bigrams(a), bigrams(b)
    return len(A & B) / max(1, len(A | B))

def cover(a, b):   # 新しい題の2文字の組のうち、既存の題に入っている割合（長い既存の題に飲み込まれる形を止める）
    A, B = bigrams(a), bigrams(b)
    return len(A & B) / max(1, len(A))

def esc(t):   # spec の文は素の文。<strong>…</strong> だけ通す
    t = html.escape(t, quote=False)
    return t.replace('&lt;strong&gt;', '<strong>').replace('&lt;/strong&gt;', '</strong>')

def build(spec, source, existing):
    s = spec
    q, name, h = s['question'], s['product_name'], s['handle']
    src = norm(source)
    # ---- 形の決まり ----
    assert q.endswith('？'), '題は質問の形（？で終わる）'
    assert 12 <= len(q) <= 48, f'題の長さ {len(q)}（12〜48字）'
    assert re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*-qa', h), 'handle は英小文字・数字・ハイフンで、-qa で終わる'
    assert len(s['seo_title']) <= 60 and len(s['seo_desc']) <= 120 and len(s['summary']) <= 160, 'SEO・要約の長さ'
    assert 3 <= len(s['answer']) <= 4, '答えは3〜4文'
    lead = ''.join(s['answer'])
    assert name not in lead and 'LOOTY' not in lead, '最初の答えに商品名を出さない'
    assert 3 <= len(s['steps_free']) <= 6, '道具なしの手順は3〜6個'
    assert 2 <= len(s['facts']) <= 6, '商品の事実は2〜6個'
    assert len(s['faq']) == 3, 'よくある質問は3つ'
    assert s.get('image') and s['image'].get('url', '').startswith('https://cdn.shopify.com/'), '画像は必須（2026-12-16 ユーザー「画像いれなきゃ意味がない」）: 商品画像の URL と alt を入れる'
    # ---- 商品の事実は元の文に必ずある（作り話を止める） ----
    for label, value, quote in s['facts']:
        assert norm(quote) in src, f'事実「{label}」の引用が商品ページに無い: {quote}'
        assert norm(value) in norm(quote) or all(norm(x) in norm(quote) for x in re.findall(r'[0-9０-９]+(?:\.[0-9]+)?', value)), \
            f'事実「{label}」の値が引用と合わない: {value} / {quote}'
    for t in s.get('product_how', []):
        assert norm(t[2]) in src, f'使い方の引用が商品ページに無い: {t[2]}'
    # ---- 既存の記事と重ならない ----
    for e in existing:
        assert e['handle'] != h, f'handle が既存と同じ: {h}'
        r = sim(q, e['title']); c = cover(q, e['title'])
        assert r < 0.45 and c < 0.6, f'題が既存の記事と似すぎ（似ている度 {r:.2f}・重なり {c:.2f}）: {e["title"]}'
    # ---- 本文 ----
    P = []
    P.append(f'<p class="lead">{"".join(esc(x) for x in s["answer"])}</p>')
    P.append(f'<span class="kick">なぜ？</span>\n<h2>{esc(s["why_title"])}</h2>')
    P += [f'<p>{esc(x)}</p>' for x in s['why']]
    P.append(f'<span class="kick">まずは</span>\n<h2>{esc(s["free_title"])}</h2>')
    P.append('<ol class="steps">\n' + '\n'.join(f'<li><strong>{esc(a)}</strong>{esc(b)}</li>' for a, b in s['steps_free']) + '\n</ol>')
    if s.get('caution'):
        P.append(f'<div class="note">{esc(s["caution"])}</div>')
    P.append(f'<span class="kick">それでも残るなら</span>\n<h2>{esc(s["product_title"])}</h2>')
    P += [f'<p>{esc(x)}</p>' for x in s['product_intro']]
    if s.get('image'):
        P.append(f'<figure><img src="{s["image"]["url"]}" alt="{html.escape(s["image"]["alt"])}" loading="lazy"></figure>')
    P.append('<div class="tbl"><table>\n<tr><th>項目</th><th>内容</th></tr>\n' +
             '\n'.join(f'<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>' for a, b, _ in s['facts']) + '\n</table></div>')
    if s.get('product_how'):
        P.append('<ol class="steps">\n' + '\n'.join(f'<li><strong>{esc(a)}</strong>{esc(b)}</li>' for a, b, _ in s['product_how']) + '\n</ol>')
    P.append('<span class="kick">よくある質問</span>\n<h2>よくある質問</h2>')
    P += [f'<div class="qa"><div class="q">{esc(a)}</div>\n<p>{esc(b)}</p></div>' for a, b in s['faq']]
    P.append(f'<a class="cta" href="{s["product_url"]}">LOOTY {esc(name)}を見る</a>\n<p class="price">{esc(s["price"])}</p>')
    body = '\n'.join(P)
    text = re.sub(r'<[^>]+>', '', body)
    for w in BAN:
        assert w not in text and w not in q and w not in s['seo_title'] and w not in s['seo_desc'] and w not in s['summary'], f'使わない言葉: {w}'
    n = len(norm(text))
    assert 1000 <= n <= 4500, f'本文の長さ {n}字（1,000〜4,500字）'
    html_ = f'<div class="lty">\n{CSS}\n\n{body}\n</div>'
    tags = ['Q&A', 'aeo-qa', f'pid-{s["pid"]}', name]
    art = {'blogId': BLOG, 'title': q, 'handle': h, 'author': {'name': 'LOOTY'}, 'tags': tags, 'isPublished': True,
           'summary': s['summary'], 'body': html_.replace('\n', ''),
           'metafields': [{'namespace': 'global', 'key': 'title_tag', 'type': 'single_line_text_field', 'value': s['seo_title']},
                          {'namespace': 'global', 'key': 'description_tag', 'type': 'single_line_text_field', 'value': s['seo_desc']}]}
    if s.get('image'):
        art['image'] = {'url': s['image']['url'], 'altText': s['image']['alt']}
    return {'article': art}, html_, n

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1], encoding='utf-8'))
    source = open(sys.argv[2], encoding='utf-8').read()
    existing = json.load(open(sys.argv[3], encoding='utf-8'))
    out = sys.argv[4]; os.makedirs(out, exist_ok=True)
    v, html_, n = build(spec, source, existing)
    h = spec['handle']
    json.dump(v, open(f'{out}/vars_{h}.json', 'w', encoding='utf-8'), ensure_ascii=False)
    open(f'{out}/draft_{h}.html', 'w', encoding='utf-8').write(html_ + '\n')
    print(f'OK {h}｜題 {len(spec["question"])}字｜本文 {n}字｜タグ {v["article"]["tags"]}')
