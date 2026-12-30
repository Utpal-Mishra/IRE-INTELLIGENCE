"""Private interactive terminal explorer; no HTTP listener or external AI."""
import json
from .engine import EvidenceEngine
from .profile_navigation import discover, contextual_evidence


def main():
    engine = EvidenceEngine()
    selected = None
    try:
        print("Private intelligence explorer. Commands: search QUERY, select ID, profile, relationships, sources, brief, quit")
        while True:
            try:
                line = input("ire> ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            command, _, value = line.partition(" ")
            try:
                if command == "quit":
                    break
                if command == "search":
                    selected = None
                    result = discover(engine, value)
                elif command == "select":
                    selected = None
                    result = contextual_evidence(engine, value, "profile")
                    if result["status"] == "profile_candidate":
                        selected = result["data"]["entity"]["id"]
                elif command in {"profile", "relationships", "sources", "brief"} and selected:
                    result = contextual_evidence(engine, selected, command)
                else:
                    print("Select an exact entity first or use search.")
                    continue
                print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
            except ValueError as exc:
                print("Request rejected:", str(exc))
    finally:
        engine.close()


if __name__ == "__main__":
    main()
