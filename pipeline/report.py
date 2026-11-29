"""Rapport de métriques à partir des logs JSON de results/.

usage :
    python -m pipeline.report                      # rapport sur le dernier run de results/
    python -m pipeline.report results/run_a results/run_b   # compare plusieurs runs
    python -m pipeline.report -o results/REPORT.md # écrit le rapport dans un fichier
"""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

from pipeline.agents.coder import ROOT

NORM_ERROR = re.compile(r"^Error:\s+(\w+)", re.MULTILINE)


def load_latest(directory: Path) -> list[dict]:
    """Le log le plus récent de chaque fonction du dossier."""
    latest = {}
    for path in directory.glob("*.json"):
        log = json.loads(path.read_text())
        name = log["function"]
        if name not in latest or log["started_at"] > latest[name]["started_at"]:
            latest[name] = log
    return sorted(latest.values(), key=lambda log: log["started_at"])


def attempt_errors(attempt: dict) -> list[str]:
    """Erreurs d'une tentative : codes norminette (hors header) et étape de test."""
    errors = []
    if not attempt["norm"]["passed"]:
        codes = NORM_ERROR.findall(attempt["norm"]["raw_output"])
        errors += [f"norme:{code}" for code in codes if code != "INVALID_HEADER"]
    if not attempt["tests"]["passed"]:
        errors.append(f"tests:{attempt['tests']['stage']}")
    return errors


def summarize(logs: list[dict]) -> dict:
    passed = [log for log in logs if log["passed"]]
    first_try = [log for log in passed if len(log["attempts"]) == 1]
    return {
        "max_attempts": max(log["max_attempts"] for log in logs),
        "format": "oui" if all(log.get("format", True) for log in logs) else "non",
        "functions": len(logs),
        "pass@1": len(first_try),
        "pass@k": len(passed),
        "mean_attempts": sum(len(log["attempts"]) for log in passed) / len(passed) if passed else 0,
        "duration": sum(a["duration"] for log in logs for a in log["attempts"]),
    }


def pct(part: int, total: int) -> str:
    return f"{part}/{total} ({100 * part / total:.0f} %)" if total else "-"


def summary_table(rows: list[tuple[str, dict]]) -> str:
    lines = [
        "| Run | Budget | Formateur | Fonctions | pass@1 | Validées | Tentatives moy. (validées) | Durée |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for name, s in rows:
        lines.append(
            f"| {name} | {s['max_attempts']} | {s['format']} | {s['functions']} | {pct(s['pass@1'], s['functions'])} "
            f"| {pct(s['pass@k'], s['functions'])} | {s['mean_attempts']:.2f} | {s['duration']:.0f} s |"
        )
    return "\n".join(lines)


def functions_table(logs: list[dict]) -> str:
    lines = [
        "| Fonction | Statut | Tentatives | Erreurs rencontrées | Durée |",
        "|---|---|---|---|---|",
    ]
    for log in logs:
        errors = Counter(e for a in log["attempts"] for e in attempt_errors(a))
        errors_str = ", ".join(f"{e} ×{n}" if n > 1 else e for e, n in errors.most_common()) or "-"
        status = "✅" if log["passed"] else "❌"
        duration = sum(a["duration"] for a in log["attempts"])
        lines.append(
            f"| `{log['function']}` | {status} | {len(log['attempts'])}/{log['max_attempts']} "
            f"| {errors_str} | {duration:.0f} s |"
        )
    return "\n".join(lines)


def errors_table(logs: list[dict]) -> str:
    errors = Counter(e for log in logs for a in log["attempts"] for e in attempt_errors(a))
    if not errors:
        return "Aucune erreur."
    lines = ["| Erreur | Occurrences |", "|---|---|"]
    lines += [f"| {e} | {n} |" for e, n in errors.most_common()]
    return "\n".join(lines)


def report(directories: list[Path]) -> str:
    runs = [(str(d.relative_to(ROOT)) if d.is_relative_to(ROOT) else str(d), load_latest(d)) for d in directories]
    runs = [(name, logs) for name, logs in runs if logs]
    if not runs:
        return "Aucun log trouvé."

    parts = ["# Rapport du pipeline", "", "## Résumé", "", summary_table([(n, summarize(l)) for n, l in runs])]
    for name, logs in runs:
        title = f" — {name}" if len(runs) > 1 else ""
        parts += [
            "", f"## Détail par fonction{title}", "", functions_table(logs),
            "", f"## Erreurs les plus fréquentes{title}", "", errors_table(logs),
        ]
    return "\n".join(parts) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Rapport de métriques du pipeline")
    parser.add_argument("dirs", nargs="*", help="dossiers de runs (défaut : le plus récent de results/)")
    parser.add_argument("-o", "--output", help="fichier Markdown de sortie")
    args = parser.parse_args()

    dirs = [(ROOT / d).resolve() for d in args.dirs]
    if not dirs:
        runs = sorted(d for d in (ROOT / "results").iterdir() if d.is_dir()) if (ROOT / "results").is_dir() else []
        dirs = runs[-1:]
    text = report(dirs)
    if args.output:
        (ROOT / args.output).write_text(text)
        print(f"Rapport écrit dans {args.output}")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
