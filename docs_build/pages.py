import json,subprocess,sys,re
sys.path
pdf=sys.argv[1]
n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout).group(1))
txt=[subprocess.run(['pdftotext','-f',str(i),'-l',str(i),'-layout',pdf,'-'],capture_output=True,text=True).stdout for i in range(1,n+1)]
norm=lambda s:re.sub(r'\s+',' ',s)
heads=json.loads(subprocess.run(['node','-e','const C=require("./content.js");const h=[];for(const p of C.parts){h.push(p.title);for(const s of p.sections)h.push(s.h)};h.push("References");console.log(JSON.stringify(h))'],capture_output=True,text=True).stdout)
out={}
for h in heads:
    key=norm(h)[:45]
    for i in range(2,n):  # skip cover (1) and TOC (2)
        if key in norm(txt[i]): out[h]=i+1; break
    else: out[h]=None
json.dump(out,open('pages.json','w'),indent=0); print(n,'pages', out)
