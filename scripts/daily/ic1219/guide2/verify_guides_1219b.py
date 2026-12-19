# 12/19 に公開した 74〜78本目（商品紹介記事・広告を止めた5商品）が下書きと同じ中身か、公開ページに本文と画像が出ているかを確かめる
import json, re, subprocess, html, urllib.parse, sys, os, time
D = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, D)
import build_guides_1219b as G
B = G.B
SP = '/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/guide_1219b/pub'
TMP = '/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/guide_1219b/build_tmp'
os.makedirs(SP, exist_ok=True); os.makedirs(TMP, exist_ok=True)
J = json.load(open(D + 'registered_1219b_raw.json', encoding='utf-8'))['data']
reg = {n['handle']: n for n in J['nodes']}
norm = lambda x: re.sub(r'>\s+<', '><', x.replace('\n', '')).strip()
text = lambda x: [html.unescape(t.strip()) for t in re.split(r'<[^>]+>', re.sub(r'<style>.*?</style>', '', x, flags=re.S)) if len(t.strip()) >= 6]
idx = subprocess.run(['curl', '-s', '-L', 'https://looty-japan.com/blogs/' + urllib.parse.quote('ニュース')], capture_output=True, text=True).stdout
top = list(dict.fromkeys(re.findall(r'blogs/[^"]*?/([a-z0-9\-]+)"', idx)))
out = []
for no, k in ((74, 'necklumbar'), (75, 'heatseat'), (76, 'golfgrip'), (77, 'doorbox'), (78, 'wiperrefresh')):
    path, n, _, _, _, v = B.build(k, None, TMP, date='2026-12-19'); a = v['article']
    s = reg[a['handle']]; mf = {m['key']: m['value'] for m in s['metafields']['nodes']}
    same = dict(本文=norm(s['body']) == norm(a['body']), タイトル=s['title'] == a['title'], 要約=s['summary'] == a['summary'],
                タグ=sorted(s['tags']) == sorted(a['tags']), SEOタイトル=mf.get('title_tag') == a['metafields'][0]['value'],
                SEO説明=mf.get('description_tag') == a['metafields'][1]['value'], 公開=s['isPublished'] is True, 著者=s['author']['name'] == 'LOOTY')
    url = 'https://looty-japan.com/blogs/' + urllib.parse.quote(s['blog']['handle']) + '/' + s['handle']
    f = f'{SP}/pub_{k}.html'
    for tries in range(4):   # 店の接続確認（429）に当たったら、間をあけて開き直す
        r = subprocess.run(['curl', '-s', '-L', '-A', 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1', '-o', f, '-w', '%{http_code}', url], capture_output=True, text=True)
        if r.stdout == '200': break
        time.sleep(45)
    page = html.unescape(open(f, encoding='utf-8', errors='replace').read())
    pieces = text(a['body']); miss = [t for t in pieces if t not in page]
    imgs = re.findall(r'<img src="([^"]+)"', a['body']); imiss = [u for u in imgs if u.split('?')[0].split('/')[-1] not in page]
    line = (f"{no}本目 {B.A[k]['name']}｜{s['id'].split('/')[-1]}｜公開 {s['publishedAt']}（UTC）\n  URL: https://looty-japan.com/blogs/{s['blog']['handle']}/{s['handle']}\n"
            f"  登録内容と下書きの一致: {' '.join(f'{x}={y}' for x, y in same.items())}\n"
            f"  公開ページ: HTTP {r.stdout}・本文の文 {len(pieces) - len(miss)}/{len(pieces)} が出ている・画像 {len(imgs) - len(imiss)}/{len(imgs)}・"
            f"タイトルあり={a['title'] in page}・ブログ一覧に {'あり（' + str(top.index(s['handle']) + 1) + '番目）' if s['handle'] in top else 'なし'}"
            + (f"\n  出ていない文: {miss[:5]}" if miss else '') + (f"\n  出ていない画像: {imiss}" if imiss else ''))
    assert all(same.values()), (k, same)
    out.append(line); time.sleep(20)
dup = [h for h in reg if sum(1 for t in top if t == h) > 1]
out.append(f"同じ handle の重複: {dup or 'なし'}（ブログ一覧の先頭 {len(top)} 件で確認）・ブログの記事数 {J['blog']['articlesCount']['count']}")
print('\n'.join(out)); open(D + 'verify_guides_1219b.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
