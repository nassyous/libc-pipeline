"""Agent 3 : lance les tests contre la libc et rédige le prompt de correction pour l'agent 1."""

import re
import sys
from pathlib import Path

import ollama

from pipeline.agents.coder import ROOT, llm_options, load_yaml
from pipeline.agents.norm_reviewer import number_lines, strip_code_blocks
from pipeline.tools.header import strip_header
from pipeline.tools.tester import run_tests


def clean_output(raw_output: str, source: Path, offset: int) -> str:
    """Raccourcit les chemins du fichier généré et recale ses lignes sans le header."""
    pattern = re.compile(rf"(?:\S*/)?{re.escape(source.name)}:(\d+)")
    return pattern.sub(lambda m: f"{source.name}:{int(m.group(1)) - offset}", raw_output)


def review(source: str | Path, spec: dict, config: dict) -> dict:
    """Renvoie {passed, stage, feedback, raw_output}. feedback vaut None si les tests passent."""
    source = Path(source)
    test_file = ROOT / spec["test_file"]
    result = run_tests(
        source,
        test_file,
        spec.get("allowed_functions") or [],
        build_dir=ROOT / config["paths"]["build"],
        timeout=config["tester"]["timeout"],
    )
    if result["passed"]:
        return {**result, "feedback": None}

    code = source.read_text()
    body = strip_header(code)
    offset = len(code.splitlines()) - len(body.splitlines())
    output = clean_output(result["raw_output"], source, offset)

    agent = config["agents"]["test_reviewer"]
    client = ollama.Client(host=config["ollama"]["host"])
    response = client.chat(
        model=agent["model"],
        messages=[
            {"role": "system", "content": (ROOT / agent["prompt"]).read_text()},
            {
                "role": "user",
                "content": (
                    f"Fonction de référence : `{spec['reference']}`\n\n"
                    f"Code ({source.name}) :\n{number_lines(body)}\n\n"
                    f"Fichier de test :\n```c\n{test_file.read_text()}```\n\n"
                    f"Étape qui a échoué : {result['stage']}\n\n"
                    f"Sortie :\n```\n{output}\n```"
                ),
            },
        ],
        options=llm_options(agent, config),
    )
    feedback = (
        f"## Erreurs de test (étape : {result['stage']})\n\n"
        f"{strip_code_blocks(response.message.content)}\n\n"
        f"Sortie brute :\n```\n{output}\n```"
    )
    return {**result, "feedback": feedback}


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit("usage: python -m pipeline.agents.test_reviewer specs/<fonction>.yaml workspace/<fonction>.c")
    result = review(sys.argv[2], load_yaml(sys.argv[1]), load_yaml("config.yaml"))
    print("OK" if result["passed"] else result["feedback"])


if __name__ == "__main__":
    main()
