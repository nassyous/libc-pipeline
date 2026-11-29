"""Agent 2 - outil : vérifie la norme 42 du code généré."""

import subprocess
from pathlib import Path

TIMEOUT = 30.0


def run_norminette(source: str | Path) -> dict:
    """Renvoie {passed, raw_output}. Le verdict vient du code de retour."""
    try:
        proc = subprocess.run(
            ["norminette", "--no-colors", str(source)],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            timeout=TIMEOUT,
        )
    except FileNotFoundError:
        raise RuntimeError("norminette introuvable : active le venv (pip install -r requirements.txt)")
    except subprocess.TimeoutExpired:
        return {"passed": False, "raw_output": f"norminette n'a pas répondu en {TIMEOUT}s"}
    return {"passed": proc.returncode == 0, "raw_output": proc.stdout}
