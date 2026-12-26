# 12/26 に公開した 79〜83本目（商品紹介記事・5商品）が下書きと同じ中身か、公開ページに本文と画像が出ているかを確かめる
# 使い方: python3 verify_guides_1226.py        … 登録内容と下書きの一致だけ
#         python3 verify_guides_1226.py pub    … 公開ページも1本ずつ25秒あけて開く（403・429 が出たらそこで止める。開き直さない）
import json, re, subprocess, html, urllib.parse, sys, os, time
D = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, D)
import build_guides_1226 as G
B = G.B
SP = '/tmp/claude-0/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54/scratchpad/guide_1226/'
PUB, TMP = SP + 'pub', SP + 'build_tmp'
os.makedirs(PUB, exist_ok=True); os.makedirs(TMP, exist_ok=True)
J = json.load(open(D + 'registered_1226_raw.json', encoding='utf-8'))['data']
reg = {n['handle']: n for n in J['nodes']}
norm = lambda x: re.sub(r'>\s+<', '><', x.replace('\n', '')).strip()
text = lambda x: [html.unescape(t.strip()) for t in re.split(r'<[^>]+>', re.sub(r'<style>.*?</style>', '', x, flags=re.S)) if len(t.strip()) >= 6]
stem = lambda u: u.split('?')[0].split('/')[-1].rsplit('.', 1)[0]
UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'
do_pub, stopped, out, ng = 'pub' in sys.argv[1:], '', [], 0
for i, (no, k) in enumerate(((79, 'heelup'), (80, 'cliplight'), (81, 'hotbeauler'), (82, 'washmop'), (83, 'spinscrub'))):
    G.make(k, TMP); a = json.load(open(f'{TMP}/vars_{k}.json', encoding='utf-8'))['article']
    s = reg[a['handle']]; mf = {m['key']: m['value'] for m in s['metafields']['nodes']}
    imgs = re.findall(r'<img src="([^"]+)"', a['body'])
    same = dict(本文=norm(s['body']) == norm(a['body']), タイトル=s['title'] == a['title'], 要約=s['summary'] == a['summary'],
                タグ=sorted(s['tags']) == sorted(a['tags']), SEOタイトル=mf.get('title_tag') == a['metafields'][0]['value'],
                SEO説明=mf.get('description_tag') == a['metafields'][1]['value'], 公開=s['isPublished'] is True, 著者=s['author']['name'] == 'LOOTY',
                画像=re.findall(r'<img src="([^"]+)"', s['body']) == imgs and stem(s['image']['url']) == stem(a['image']['url']) and s['image']['altText'] == a['image']['altText'])
    ng += not all(same.values())
    line = (f"{no}本目 {B.A[k]['name']}｜{s['id'].split('/')[-1]}｜公開 {s['publishedAt']}（UTC）\n  URL: https://looty-japan.com/blogs/{s['blog']['handle']}/{s['handle']}\n"
            f"  登録内容と下書きの一致: {'OK' if all(same.values()) else 'NG'}（{' '.join(f'{x}={y}' for x, y in same.items())}）")
    if do_pub and not stopped:
        if i: time.sleep(25)
        f = f'{PUB}/pub_{k}.html'
        url = 'https://looty-japan.com/blogs/' + urllib.parse.quote(s['blog']['handle']) + '/' + s['handle']
        code = subprocess.run(['curl', '-s', '-L', '--max-time', '60', '-A', UA, '-o', f, '-w', '%{http_code}', url], capture_output=True, text=True).stdout
        if code != '200':
            stopped = code; line += f'\n  公開ページ: HTTP {code} → 未確認（お店の接続確認などで開けない。開き直さずここで止めた）'
        else:
            page = html.unescape(open(f, encoding='utf-8', errors='replace').read())
            pieces = text(a['body']); miss = [t for t in pieces if t not in page]
            imiss = [u for u in imgs if u.split('?')[0].split('/')[-1] not in page]
            ok = not miss and not imiss and a['title'] in page
            line += (f"\n  公開ページ: {'OK' if ok else 'NG'}・HTTP 200・本文の文 {len(pieces) - len(miss)}/{len(pieces)} が出ている・画像 {len(imgs) - len(imiss)}/{len(imgs)}・タイトルあり={a['title'] in page}"
                     + (f"\n  出ていない文: {miss[:5]}" if miss else '') + (f"\n  出ていない画像: {imiss}" if imiss else ''))
    elif do_pub: line += '\n  公開ページ: 未確認（前の1本で止めたので開いていない）'
    out.append(line)
out.append(f"登録内容の NG: {ng}本・ブログの記事数 {J['blog']['articlesCount']['count']}（登録前 133）" + (f'・公開ページは HTTP {stopped} で止めた' if stopped else ''))
print('\n'.join(out)); open(D + 'verify_guides_1226.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
