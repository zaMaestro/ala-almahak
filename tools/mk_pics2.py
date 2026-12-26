# apply pics_map.txt (key list|Commons file) to bank.js in place; run after mk_round3.py
import json,hashlib,urllib.parse as U,collections
P="/home/claude/ala-almahak/public/bank.js"; L=open("/home/claude/game2/bank_nopics.js").read().split("\n"); B=json.loads(L[0][13:].rstrip().rstrip(";"))
def url(f,w=500):
    h=hashlib.md5(f.encode()).hexdigest(); q=U.quote(f,safe="()!,*:@-_.~'"); return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{w}px-{q}"+(".png" if f.lower().endswith(".svg") else "")
M={}
for l in (open("/home/claude/game2/pics.txt").read()+"\n"+open("/home/claude/game2/pics2.txt").read()).split("\n"):
    if "|" in l:
        k,f=l.split("|",1)
        for x in k.split(","): M[x]=f.strip()
Q=[]
for s in B["sahrat"]:
    for c in s["board"]["cats"]: Q+=[(q,c["theme"]) for q in c["q"]]
    for x in s["buzzer"]["sets"]: Q+=[(q,x["tk"]) for q in [x["starter"],*x["bonus"]]]
    Q+=[(q,q["theme"]) for q in s["secret"]["q"]]
for l in B["letters"]: Q+=[(q,q["theme"]) for q in B["letters"][l]]
old=json.load(open("/tmp/allq.json")); assert len(Q)==len(old) and all(a[0]["q"]==b[1] or a[0]["q"]==b[0] for a,b in zip(Q,old)),"order"
pool=collections.defaultdict(list); hum=[]
for k,f in M.items():
    if k[:2]=="b.": pool[k.split(".")[1]].append(f)
    if k.startswith("h."): hum.append(f)
for t in {t for _,t in Q}: 
    if not pool[t]: print("EMPTY POOL",t); pool[t]=pool["culture"]
for l in open("/home/claude/game2/ext.tsv"):
    a,b=l.rstrip("\n").split("\t"); Q[int(a)][0]["x"]=b
st=collections.Counter(); pk=lambda p,s:p[int(hashlib.md5(s.encode()).hexdigest(),16)%len(p)]
for i,(q,t) in enumerate(Q):
    im=q.get("img"); src=im.get("src","") if isinstance(im,dict) else ""
    if src and not src.startswith("http") and not __import__("os").path.exists("/home/claude/ala-almahak/public/"+src): print("missing",src); q.pop("img")
    if q.get("img"): st["had"]+=1; continue
    f=M.get(str(i)); st["photo" if f else "pool"]+=1; q["img"]={"src":url(f or pk(pool[t],q["q"])),"cap":"","withQ":False}
for n,s in enumerate(B["sahrat"]):
    for kind in("acting","hum"):
        for ri,r in enumerate(s[kind]["rounds"]):
            for i,w in enumerate(r["words"]):
                if w.get("img"): continue
                f=M.get(f"{'w' if kind=='acting' else 'h'}{s['id']}.{ri}.{i}"); st[kind+(" photo" if f else " pool")]+=1
                w["img"]={"src":url(f or pk(hum if kind=="hum" else pool.get(r.get("theme")) or pool["culture"],w["w"]))}
HF=dict(l.rstrip("\n").split("|",1) for l in open("/home/claude/game2/hl_files.txt"))
for l,q,a,x,t,w in json.load(open("/home/claude/game2/hl.json")):
    if w not in HF: st["hard pool"]+=1
    it=dict(q=q,a=a,x=x,theme=t,lvl=3,img={"src":url(HF.get(w) or pk(pool[t],q)),"cap":"","withQ":False}); B["letters"][l].append(it); Q.append((it,t)); st["hard"]+=1
B["backdrops"]={t:url(p[0],1280) for t,p in pool.items()}; B["thumbs"]={t:url(p[-1],330) for t,p in pool.items()}
L[0]="window.BANK2="+json.dumps(B,ensure_ascii=False)+";"; open(P,"w").write("\n".join(L)); print(st,{t:len(p) for t,p in pool.items()},len(hum)); print(len(L[0]))
json.dump(sorted({x["img"]["src"] for x,_ in Q}|{w["img"]["src"] for s in B["sahrat"] for k in("acting","hum") for r in s[k]["rounds"] for w in r["words"]}|set(B["backdrops"].values())|set(B["thumbs"].values())),open("/tmp/urls.json","w"))
