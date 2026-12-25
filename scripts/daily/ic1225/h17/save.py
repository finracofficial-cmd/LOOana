# 会話の記録から、15時台の取得（Shopify: pz/tz/hz/cz・Meta 広告別）を保存する
import json, glob, os
src = sorted(glob.glob('/root/.claude/projects/-home-user-LOOana/*.jsonl'), key=os.path.getmtime)[-1]
shop = meta = None
for line in open(src, encoding='utf-8'):
    if '"hz"' not in line and 'hz\\"' not in line and 'd4a046bf647ba9b4' not in line: continue
    try: c = json.loads(line)
    except Exception: continue
    ct = (c.get('message') or {}).get('content')
    if not isinstance(ct, list): continue
    for b in ct:
        if not isinstance(b, dict) or b.get('type') != 'tool_result': continue
        t = b.get('content')
        t = t if isinstance(t, str) else ''.join(x.get('text', '') for x in t if isinstance(x, dict))
        if t.startswith('{"data"') and '"hz"' in t and '"cz"' in t: shop = json.loads(t)
        if t.startswith('{"success"') and 'd4a046bf647ba9b4' in t: meta = json.loads(t)
assert shop and meta
s = json.dumps(shop, ensure_ascii=False); assert '/checkouts/' not in s
open('shop_1717_raw.json', 'w', encoding='utf-8').write(s)
json.dump(meta, open('meta_ad_1717_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
