"""Agent 1 : écrit la fonction C demandée par la spec."""

import re
import sys
from pathlib import Path

import ollama
import yaml

from pipeline.tools.header import add_header

ROOT = Path(__file__).resolve().parents[2]

CODE_BLOCK = re.compile(r"```(?:c|C)?[ \t]*\n(.*?)```", re.DOTALL)


def load_yaml(path: str | Path) -> dict:
    with open(ROOT / path) as f:
        return yaml.safe_load(f)


def llm_options(agent: dict, config: dict) -> dict:
    """Options Ollama d'un agent : température, et seed si fixé (runs reproductibles)."""
    options = {"temperature": agent["temperature"]}
    if config["ollama"].get("seed") is not None:
        options["seed"] = config["ollama"]["seed"]
    return options


def build_request(spec: dict) -> str:
    allowed = ", ".join(spec.get("allowed_functions") or []) or "aucune"
    includes = ", ".join(f"<{inc}>" for inc in spec.get("includes") or []) or "aucun"
    return (
        f"Écris la fonction `{spec['name']}`.\n\n"
        f"Prototype : `{spec['prototype']}`\n\n"
        f"Comportement attendu (identique à `{spec['reference']}` de la libc) :\n"
        f"{spec['description'].strip()}\n\n"
        f"Includes : {includes}\n"
        f"Fonctions externes autorisées : {allowed}"
    )


def init_messages(spec: dict, system_prompt: str) -> list[dict]:
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": build_request(spec)},
    ]


def extract_code(text: str) -> str:
    """Premier bloc ```c de la réponse, sinon la réponse entière."""
    match = CODE_BLOCK.search(text)
    code = match.group(1) if match else text
    return code.strip() + "\n"


def generate(spec: dict, messages: list[dict], config: dict) -> tuple[Path, list[dict]]:
    """Appelle le modèle, écrit workspace/<name>.c avec le header 42.

    Renvoie le chemin du fichier et l'historique complété par la réponse.
    """
    agent = config["agents"]["coder"]
    client = ollama.Client(host=config["ollama"]["host"])
    response = client.chat(
        model=agent["model"],
        messages=messages,
        options=llm_options(agent, config),
    )
    content = response.message.content
    messages = messages + [{"role": "assistant", "content": content}]

    workspace = ROOT / config["paths"]["workspace"]
    workspace.mkdir(parents=True, exist_ok=True)
    source = workspace / f"{spec['name']}.c"
    source.write_text(extract_code(content))
    add_header(source)
    return source, messages


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("usage: python -m pipeline.agents.coder specs/<fonction>.yaml")
    config = load_yaml("config.yaml")
    spec = load_yaml(sys.argv[1])
    system_prompt = (ROOT / config["agents"]["coder"]["prompt"]).read_text()
    source, _ = generate(spec, init_messages(spec, system_prompt), config)
    print(source)


if __name__ == "__main__":
    main()
