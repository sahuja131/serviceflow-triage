import json
from pathlib import Path
from serviceflow import route
cases=json.loads(Path(__file__).with_name("evaluation.json").read_text())
rows=[]
for c in cases:
    actual=route(c["ticket"])
    good=(actual["status"],actual["source"])==(c["status"],c["source"]) and actual["review_required"]
    rows.append({"ticket":c["ticket"],"expected":(c["status"],c["source"]),"actual":(actual["status"],actual["source"]),"passed":good})
print(json.dumps(rows,indent=2))
print(f"Correct route and citation: {sum(r['passed'] for r in rows)}/{len(rows)}; synthetic developer-authored cases only")
