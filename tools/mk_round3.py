import json,re,os,copy,sys
G="/home/claude/game2/bank/"; P="/home/claude/ala-almahak/public/bank.js"
J=lambda f:json.load(open(G+f)); BK="/home/claude/game2/live_before3.js"
if not os.path.exists(BK): open(BK,"w").write(open(P).read())
L=open(BK).read().split("\n"); B=json.loads(L[0][len("window.BANK2="):-1]); N={s["id"]:s for s in B["sahrat"]}
A={k:J(f"parts/A/{k}.json") for k in("buzzer","top10","secret","replace")}; C={k:J(f"parts/C/{k}.json") for k in("buzzer","top10","secret","acting","hum") if os.path.exists(G+f"parts/C/{k}.json")}
# replacements in nights 1-4
for r in A["replace"]+J("parts/B/replace.json"):
    n=int(r["file"][1]); 
    if "set_theme" in r:
        S=N[n]["buzzer"]["sets"]; i=next(i for i,x in enumerate(S) if x["theme"]==r["set_theme"]); S[i]=r["new"]
    else:
        c=next(c for c in N[n]["board"]["cats"] if c["id"]==r["cat"]); c["q"][r["index"]]=r["new"]
N[4]["board"]["cats"]+=J("parts/A/board_s4.json")["cats"]; N[4]["buzzer"]["sets"]+=A["buzzer"].get("s4",[])
for n in(5,6,7):
    k=f"s{n}"; g=lambda d,t:(lambda v:v if isinstance(v,list) else next((y for y in v.values() if isinstance(y,list)),[]))(d.get(t,{}).get(k) or [])
    N[n]=dict(id=n,name=f"السهرة {n}",board=dict(cats=J(f"parts/A/board_{k}.json")["cats"]+J(f"parts/B/board_{k}.json")["cats"]),
      buzzer=dict(sets=g(A,"buzzer")+g(C,"buzzer")),secret=dict(q=g(A,"secret")+g(C,"secret")),top10=dict(lists=g(C,"top10")+g(A,"top10")),acting=C["acting"][k],hum=C["hum"][k])
for n in N:
    if f"s{n}" in C["hum"]: N[n]["hum"]=C["hum"][f"s{n}"]
B["sahrat"]=[N[n] for n in sorted(N)]
f=G+"parts/D/letters.json"
if os.path.exists(f): B["letters"]=J("parts/D/letters.json")["letters"]
if B.get("letters"):
    DUP=["اللي بيعطي المسخّن لونه","30 آذار من سنة 1976","كاتب «سجّل أنا عربي»","«رجال في الشمس»","أصغر دولة بالعالم؟","أطول حيوان بالعالم؟","وشعرها كان السلّم","وقّعوا اتفاقية السلام سنة 1994","بلد نوكيا والساونا","سفينة قالوا ما بتغرق"]
    b0=sum(map(len,B["letters"].values())); B["letters"]={l:[q for q in v if not any(d in q["q"] for d in DUP)] for l,v in B["letters"].items()}; print("dropped",b0-sum(map(len,B["letters"].values())))
# ascii digits everywhere; pictures by id
T=str.maketrans("٠١٢٣٤٥٦٧٨٩","0123456789")
def w(x,key=None):
    if isinstance(x,dict): return {k:w(v,k) for k,v in x.items()}
    if isinstance(x,list): return [w(v,key) for v in x]
    return x.translate(T) if isinstance(x,str) else x
B=w(B)
pf="/home/claude/game2/pics.json"
if os.path.exists(pf):
    PIC=json.load(open(pf)); hit=0
    def pic(x):
        global hit
        if isinstance(x,dict):
            im=x.get("img")
            if isinstance(im,dict) and im.get("src") in PIC.get("fix",{}): im["src"]=PIC["fix"][im["src"]]; hit+=1
            if isinstance(x.get("q"),str) and x["q"] in PIC.get("add",{}) and not x.get("img"): x["img"]=PIC["add"][x["q"]]; hit+=1
            for v in x.values(): pic(v)
        elif isinstance(x,list): [pic(v) for v in x]
    pic(B); print("pictures",hit)
L[0]="window.BANK2="+json.dumps(B,ensure_ascii=False)+";"; open(P,"w").write("\n".join(L))
TH=set("quran history geo science nature food lang sports football f1 tech space culture riddles fun anime pal".split()); bad=[]
for n,s in N.items():
    for c in s["board"]["cats"]:
        if len(c["q"])!=5 or c.get("theme") not in TH: bad.append((n,c["id"]))
    for x in s["buzzer"]["sets"]:
        if len(x["bonus"])!=3 or x.get("tk") not in TH: bad.append((n,"buzz",x["theme"]))
    for x in s["secret"]["q"]:
        if len(x["o"])!=4 or not 0<=x["c"]<4 or x.get("theme") not in TH: bad.append((n,"sec",x["q"]))
    for x in s["top10"]["lists"]:
        if len(x["items"])!=10: bad.append((n,"top",x["title"]))
    print(n,len(s["board"]["cats"]),len(s["buzzer"]["sets"]),len(s["secret"]["q"]),len(s["top10"]["lists"]),[len(r["words"]) for r in s["hum"]["rounds"]],len(s["acting"]["rounds"]))
print("letters",{k:len(v) for k,v in B.get("letters",{}).items()}); print("bad",bad)
