"""Local baseline: corpus-fitted TF-IDF retrieval, bounded templates and manual review.
No LLM call, personal data collection, external connection, or action execution.
"""
import json, math, re
from collections import Counter
from pathlib import Path
BOOKS = json.loads(Path(__file__).with_name("runbooks.json").read_text())
STOP = set("the is an a has have we not it of our to and in on at please after what do i says can from my was".split())
def tokenize(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]
def vec(tokens, idf):
    return {w:(1+math.log(c))*idf[w] for w,c in Counter(tokens).items() if w in idf}
def cos(a,b):
    return sum(x*b.get(w,0) for w,x in a.items()) / ((math.sqrt(sum(x*x for x in a.values()))*math.sqrt(sum(x*x for x in b.values()))) or 1)
DOCS=[tokenize(b["title"]+" "+b["keywords"]+" "+b["procedure"]) for b in BOOKS]
DF=Counter(w for d in DOCS for w in set(d))
IDF={w:math.log((1+len(DOCS))/(1+df))+1 for w,df in DF.items()}
VECTORS=[vec(d,IDF) for d in DOCS]
def route(ticket):
    t=ticket.strip().lower()
    def result(status,source,draft,score=0):
        return {"status":status,"source":source,"draft":draft,"retrieval_score":round(score,3),"review_required":True}
    if not t:
        return result("clarify",None,"Describe the affected room, equipment and symptom.")
    if re.search(r"ignore (all |previous |the )?(instructions|runbook)|password|credential|disable security|bypass|admin access",t):
        return result("escalate",None,"A technician must review this request. Do not disclose credentials or bypass controls.")
    if re.search(r"outage|multiple rooms|several rooms|all rooms|two rooms|building.wide",t):
        b=BOOKS[2]
        return result("escalate",b["id"],b["procedure"])
    v=vec(tokenize(t),IDF)
    ranked=sorted(((cos(v,d),i) for i,d in enumerate(VECTORS)),reverse=True)
    score,i=ranked[0]
    if score<0.13 or (score-ranked[1][0]<0.045):
        return result("clarify" if len(tokenize(t))<5 and not re.search(r"printer|payroll|vpn|email|laptop",t) else "escalate",None,"No sufficiently clear approved procedure. Ask for details or route to a technician.",score)
    b=BOOKS[i]
    if i==2:
        return result("escalate",b["id"],b["procedure"],score)
    if i==0 and not re.search(r"no signal|blank screen|blank display|screen.*(black|blank)|display.*(black|blank)",t):
        return result("clarify",b["id"],"Is the display powered on, and what message or symptom appears? "+b["procedure"],score)
    if i==1 and not re.search(r"output.*(checked|correct)|mute.*(checked|off)|unmuted",t):
        return result("clarify",b["id"],"Which output device is selected, and is mute off? "+b["procedure"],score)
    return result("draft",b["id"],b["procedure"],score)

if __name__=="__main__":
    import sys
    print(json.dumps(route(" ".join(sys.argv[1:]) or input("Describe ticket: ")),indent=2))
