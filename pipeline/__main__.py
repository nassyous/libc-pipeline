import argparse
import sys

from pipeline.agents.coder import ROOT, load_yaml
from pipeline.orchestrator import new_run_dir, run


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m pipeline")
    sub = parser.add_subparsers(dest="command", required=True)

    run_parser = sub.add_parser("run", help="génère et valide des fonctions libc")
    run_parser.add_argument("functions", nargs="+", help="noms des specs (ex : strlen memcpy) ou 'all'")
    run_parser.add_argument("--max-attempts", type=int, help="budget de tentatives (remplace config et specs)")
    run_parser.add_argument("--no-format", action="store_true", help="désactive c_formatter_42")
    run_parser.add_argument("--seed", type=int, help="seed Ollama pour des runs reproductibles")
    run_parser.add_argument("--model", help="modèle Ollama des trois agents")
    run_parser.add_argument("--label", help="suffixe du dossier de résultats")
    args = parser.parse_args()

    config = load_yaml("config.yaml")
    if args.max_attempts:
        config["pipeline"]["force_max_attempts"] = args.max_attempts
    if args.no_format:
        config["pipeline"]["format"] = False
    if args.seed is not None:
        config["ollama"]["seed"] = args.seed
    if args.model:
        for agent in config["agents"].values():
            agent["model"] = args.model

    functions = args.functions
    if functions == ["all"]:
        functions = sorted(p.stem for p in (ROOT / config["paths"]["specs"]).glob("*.yaml"))

    run_dir = new_run_dir(config, args.label)
    results = [run(function, config, run_dir) for function in functions]

    passed = sum(r["passed"] for r in results)
    print(f"\n{passed}/{len(results)} fonction(s) validée(s) -> {run_dir.relative_to(ROOT)}")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
