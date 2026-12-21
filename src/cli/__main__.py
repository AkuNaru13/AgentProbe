import argparse
import json
from pathlib import Path

from src.agentprobe import regression as reg
from src.agentprobe.scenario import ScenarioMismatchError, run_scenario


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(required=True, dest="cmd")
    sub.add_parser("list-baselines")
    for cmd in ["create-baseline", "regression", "check"]:
        s = sub.add_parser(cmd)
        if cmd == "regression":
            s.add_argument("id")
        s.add_argument("file", type=Path)
    args = p.parse_args()
    try:
        if args.cmd == "list-baselines":
            result = sorted(f.stem for f in reg.BASE.glob("*.json"))
        elif args.cmd == "check":
            result = run_scenario(args.file)
        else:
            data = json.loads(args.file.read_text(encoding="utf8"))
            result = (
                reg.create_baseline(data)
                if args.cmd == "create-baseline"
                else reg.run_regression(args.id, data)
            )
    except ScenarioMismatchError as e:
        result = e.report
    except (ValueError, KeyError, TypeError, OSError):
        p.error("Invalid or unavailable input or duplicate baseline")
    print(json.dumps(result))
    if isinstance(result, dict):
        if "unknown" in result.get("verdicts", []):
            return 2
        if result.get("verdict") == "fail" or result.get("pass") is False:
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
