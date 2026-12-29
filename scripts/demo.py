"""CLI demo: python -m scripts.demo 'Show readmission rate by diagnosis'."""
import argparse
import json
from clinora.orchestrator import ClinoraAgent

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("question")
    p.add_argument("--json", action="store_true", help="Print the full evidence contract")
    args = p.parse_args()
    result = ClinoraAgent().run(args.question)
    print(json.dumps(result.to_dict(), indent=2) if args.json else result.answer)
    return 1 if result.status == "error" else 0

if __name__ == "__main__":
    raise SystemExit(main())
