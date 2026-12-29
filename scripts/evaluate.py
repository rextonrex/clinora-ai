"""Run from the project root: python -m scripts.evaluate."""
import json
import argparse
from pathlib import Path
from clinora.config import Settings
from clinora.orchestrator import ClinoraAgent
from clinora.evaluation import evaluate

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Optional JSON report destination")
    args = parser.parse_args()
    results = evaluate(ClinoraAgent(Settings(mode="mock")))
    failed = [r for r in results if not r["passed"]]
    for r in results:
        print(f"{'PASS' if r['passed'] else 'FAIL'} | {r['case']:<25} | {r['actual']:<12} | {r['latency_ms']:>7.2f} ms | {r['details']}")
    print(f"\n{len(results)-len(failed)}/{len(results)} cases passed")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return int(bool(failed))

if __name__ == "__main__":
    raise SystemExit(main())
