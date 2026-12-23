"""Run private local workflow: python -m ai_workflow manifest|ask|indicator|search|scenario."""
import argparse
import json
from .engine import EvidenceEngine

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="action",required=True)
    sub.add_parser("manifest")
    p=sub.add_parser("orchestrate");p.add_argument("question")
    p=sub.add_parser("assistant");p.add_argument("questions",nargs="+");p.add_argument("--local-model")
    for action in ("ask","search"):
        p=sub.add_parser(action);p.add_argument("query")
        if action=="search": p.add_argument("--mode",choices=("lexical","semantic","hybrid"),default="hybrid")
    p=sub.add_parser("resolve");p.add_argument("query")
    p=sub.add_parser("related");p.add_argument("entity");p.add_argument("--predicate",default="");p.add_argument("--limit",type=int,default=20)
    p=sub.add_parser("indicator");p.add_argument("identifier");p.add_argument("--period",default="")
    p=sub.add_parser("scenario");p.add_argument("exposure_id");p.add_argument("decline_percent",type=float)
    a=parser.parse_args()
    if a.action=="assistant":
        import asyncio
        from .assistant import conversation
        results=asyncio.run(conversation(a.questions,a.local_model))
        print(json.dumps(results,ensure_ascii=False,indent=2,allow_nan=False))
        if any(result["status"]=="verification_failed" for result in results): raise SystemExit(1)
        return
    if a.action=="orchestrate":
        import asyncio
        from .orchestration import run
        result=asyncio.run(run(a.question))
        print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
        if result["status"]=="verification_failed": raise SystemExit(1)
        return
    engine=EvidenceEngine()
    try:
        if a.action=="manifest": result=engine.manifest()
        elif a.action=="ask": result=engine.ask(a.query)
        elif a.action=="search": result=engine.search(a.query,mode=a.mode)
        elif a.action=="resolve": result=engine.resolve_entity(a.query)
        elif a.action=="related": result=engine.find_related_events(a.entity,a.predicate,a.limit)
        elif a.action=="indicator": result=engine.get_indicator(a.identifier,a.period)
        else: result=engine.scenario(a.exposure_id,a.decline_percent)
        print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
    finally: engine.close()

if __name__=="__main__": main()

