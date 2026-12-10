"""XR5 = IN notebook with the one asset of unknown licence removed: bgunshui/casmi26-scorer-v2-model (VT re-order weight 0.125).
Its weight goes to casmi-scorer-x1full (same public recipe, longer training), so the total neural weight stays 0.65.
usage: build_xr5.py IN.ipynb OUT.ipynb"""
import ast,base64,hashlib,json,lzma,re,sys
inp,out=sys.argv[1:3]; nb=json.load(open(inp)); PAT=re.compile(r"b85decode\('([^']+)'\)\)\nassert _v66ag_hash\.sha256\(_v66ag_body\)\.hexdigest\(\) == '([0-9a-f]+)'")
OLD="[['casmi26-scorer-v2-model/**/final_model.pt', 0.125], ['casmi-scorer-x1full/**/final_model.pt', 0.375], "; NEW="[['casmi-scorer-x1full/**/final_model.pt', 0.5], "
n=0
for c in nb['cells']:
    if c['cell_type']!='code': continue
    s=''.join(c['source']); m=PAT.search(s)
    if m:
        b=lzma.decompress(base64.b85decode(m.group(1))).decode(); assert hashlib.sha256(b.encode()).hexdigest()==m.group(2)
        if OLD in b:
            assert b.count(OLD)==1; b=b.replace(OLD,NEW); ast.parse(b); e=b.encode(); n+=1
            s=s.replace(m.group(1),base64.b85encode(lzma.compress(e,preset=9)).decode()).replace(m.group(2),hashlib.sha256(e).hexdigest()); c['source']=s
assert n==1,n
txt=[]
for c in nb['cells']:
    if c['cell_type']=='code':
        s=''.join(c['source']); ast.parse(s); m=PAT.search(s); txt.append(lzma.decompress(base64.b85decode(m.group(1))).decode() if m else s)
j='\n'.join(txt); assert 'scorer-v2-model/**' not in j; print('analog_ranker3 file embedded:',"'analog_ranker3.txt':" in j,'| v2 mentions:',j.count('scorer-v2-model'))
json.dump(nb,open(out,'w'),indent=1); print('wrote',out)
