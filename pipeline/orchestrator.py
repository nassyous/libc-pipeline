"""Orchestrateur : boucle coder -> norminette -> tests -> correction, avec un budget de tentatives."""

import copy
import json
import time
from datetime import datetime
from pathlib import Path

from pipeline.agents import coder, norm_reviewer, test_reviewer
from pipeline.agents.coder import ROOT, load_yaml
from pipeline.tools.formatter import format_c
from pipeline.tools.header import add_header, strip_header


# Quand le coder renvoie le même code, sa température augmente de ce pas
# à la tentative suivante (plafonnée à MAX_TEMPERATURE) pour le sortir de la boucle.
TEMPERATURE_STEP = 0.3
MAX_TEMPERATURE = 1.0

REPEATED_CODE = (
    "ATTENTION : ce code est identique à ta tentative précédente, qui échouait déjà "
    "avec les mêmes erreurs. Ne le renvoie pas tel quel : relis la sortie brute et "
    "change d'approche."
)


def build_correction(norm: dict, tests: dict, repeated: bool = False) -> str:
    """Fusionne les feedbacks des agents 2 et 3 en un seul message pour l'agent 1."""
    parts = [r["feedback"] for r in (norm, tests) if r["feedback"]]
    if repeated:
        parts.insert(0, REPEATED_CODE)
    return "Ta fonction contient des erreurs. Corrige-les :\n\n" + "\n\n".join(parts)


def new_run_dir(config: dict, label: str | None = None) -> Path:
    """Crée results/<date>[_<label>]/ pour regrouper les logs d'un lancement."""
    name = datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + (f"_{label}" if label else "")
    run_dir = ROOT / config["paths"]["results"] / name
    run_dir.mkdir(parents=True, exist_ok=True)
    return run_dir


def save_log(log: dict, run_dir: Path) -> str:
    path = run_dir / f"{log['function']}.json"
    path.write_text(json.dumps(log, indent=2, ensure_ascii=False))
    return str(path.relative_to(ROOT))


def run(function: str, config: dict, run_dir: Path) -> dict:
    """Lance le pipeline sur specs/<function>.yaml. Renvoie le log du run."""
    spec = load_yaml(f"{config['paths']['specs']}/{function}.yaml")
    pipeline = config["pipeline"]
    max_attempts = pipeline.get("force_max_attempts") or spec.get("max_attempts", pipeline["max_attempts"])
    use_formatter = pipeline.get("format", True)
    system_prompt = (ROOT / config["agents"]["coder"]["prompt"]).read_text()

    messages = coder.init_messages(spec, system_prompt)
    log = {
        "function": spec["name"],
        "started_at": datetime.now().isoformat(timespec="seconds"),
        "max_attempts": max_attempts,
        "format": use_formatter,
        "model": config["agents"]["coder"]["model"],
        "seed": config["ollama"].get("seed"),
        "passed": False,
        "attempts": [],
    }

    coder_config = copy.deepcopy(config)
    base_temperature = config["agents"]["coder"]["temperature"]
    for attempt in range(1, max_attempts + 1):
        start = time.monotonic()
        temperature = coder_config["agents"]["coder"]["temperature"]
        print(f"[{spec['name']}] tentative {attempt}/{max_attempts} (température {temperature:.1f})")

        source, messages = coder.generate(spec, messages, coder_config)
        if use_formatter and format_c(source):
            add_header(source)
            # L'agent 1 voit sa réponse formatée : les numéros de ligne des
            # feedbacks correspondent alors au code de son historique.
            formatted = strip_header(source.read_text())
            messages = messages[:-1] + [{"role": "assistant", "content": f"```c\n{formatted}```"}]
        norm = norm_reviewer.review(source, config)
        tests = test_reviewer.review(source, spec, config)

        log["attempts"].append({
            "attempt": attempt,
            "code": strip_header(source.read_text()),
            "norm": {"passed": norm["passed"], "raw_output": norm["raw_output"], "feedback": norm["feedback"]},
            "tests": {
                "passed": tests["passed"],
                "stage": tests["stage"],
                "raw_output": tests["raw_output"],
                "feedback": tests["feedback"],
            },
            "temperature": temperature,
            "duration": round(time.monotonic() - start, 1),
        })
        print(f"  norme : {'OK' if norm['passed'] else 'KO'} | tests : {'OK' if tests['passed'] else 'KO (' + tests['stage'] + ')'}")

        if norm["passed"] and tests["passed"]:
            log["passed"] = True
            break
        attempts = log["attempts"]
        repeated = len(attempts) > 1 and attempts[-1]["code"] == attempts[-2]["code"]
        coder_config["agents"]["coder"]["temperature"] = (
            min(MAX_TEMPERATURE, temperature + TEMPERATURE_STEP) if repeated else base_temperature
        )
        messages = messages + [{"role": "user", "content": build_correction(norm, tests, repeated)}]

    status = "validée" if log["passed"] else "échec, budget épuisé"
    print(f"[{spec['name']}] {status} en {len(log['attempts'])} tentative(s) -> {save_log(log, run_dir)}")
    return log
