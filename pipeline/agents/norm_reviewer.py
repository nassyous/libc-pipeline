"""Agent 2 : lance la norminette et rédige le prompt de correction pour l'agent 1."""

import re
import sys
from pathlib import Path

import ollama

from pipeline.agents.coder import ROOT, llm_options, load_yaml
from pipeline.tools.header import strip_header
from pipeline.tools.norm import run_norminette

LINE_NUMBER = re.compile(r"\(line:\s*(\d+)")
CODE_BLOCK = re.compile(r"```.*?(```|$)", re.DOTALL)


def strip_code_blocks(text: str) -> str:
    """Retire les blocs de code de l'explication d'un reviewer : son prompt les interdit,
    et un 7B qui recopie un bloc faux bloque le coder. Seul le code inline est gardé."""
    text = CODE_BLOCK.sub("", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def number_lines(code: str) -> str:
    return "\n".join(f"{i:3} | {line}" for i, line in enumerate(code.splitlines(), 1))


def clean_output(raw_output: str, offset: int) -> str:
    """Retire les erreurs du header et recale les lignes sur le code sans header."""
    lines = []
    for line in raw_output.splitlines():
        if "INVALID_HEADER" in line or line.endswith(": Error!"):
            continue
        lines.append(LINE_NUMBER.sub(lambda m: f"(line: {int(m.group(1)) - offset:3}", line))
    return "\n".join(lines)


def review(source: str | Path, config: dict) -> dict:
    """Renvoie {passed, feedback, raw_output}. feedback vaut None si la norme passe."""
    result = run_norminette(source)
    if result["passed"]:
        return {"passed": True, "feedback": None, "raw_output": result["raw_output"]}

    code = Path(source).read_text()
    body = strip_header(code)
    offset = len(code.splitlines()) - len(body.splitlines())
    errors = clean_output(result["raw_output"], offset)

    agent = config["agents"]["norm_reviewer"]
    client = ollama.Client(host=config["ollama"]["host"])
    response = client.chat(
        model=agent["model"],
        messages=[
            {"role": "system", "content": (ROOT / agent["prompt"]).read_text()},
            {"role": "user", "content": f"Code :\n{number_lines(body)}\n\nErreurs norminette :\n{errors}"},
        ],
        options=llm_options(agent, config),
    )
    feedback = (
        "## Erreurs de norme\n\n"
        f"{strip_code_blocks(response.message.content)}\n\n"
        f"Sortie brute de la norminette :\n```\n{errors}\n```"
    )
    return {"passed": False, "feedback": feedback, "raw_output": result["raw_output"]}


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("usage: python -m pipeline.agents.norm_reviewer workspace/<fonction>.c")
    result = review(sys.argv[1], load_yaml("config.yaml"))
    print("OK" if result["passed"] else result["feedback"])


if __name__ == "__main__":
    main()
