# 会話の記録から Meta の結果（配置別・年代×性別・12/25〜12/26）をそのまま保存する
import json,sys
T='/root/.claude/projects/-home-user-LOOana/91ae6ee3-db77-5228-ad52-aeac6ce2aa54.jsonl'
want={'900a9785db54':'place_1225_1226_raw.json','b32d11f87c7a':'agegender_1225_1226_raw.json'}
for line in open(T,encoding='utf-8'):
    if '"tool_result"' not in line: continue
    for k,fn in want.items():
        if k not in line: continue
        try: j=json.loads(line)
        except Exception: continue
        c=j.get('message',{}).get('content',[])
        for b in c if isinstance(c,list) else []:
            if b.get('type')!='tool_result': continue
            x=b.get('content'); t=x if isinstance(x,str) else ''.join(y.get('text','') for y in x if isinstance(y,dict))
            if k in t and t.lstrip().startswith('{'):
                open('scripts/daily/ic1226/mix/'+fn,'w',encoding='utf-8').write(t); print(fn,len(t))
