"""Formate le code généré selon la norme 42 (espaces, tabulations, déclarations)."""

import subprocess
from pathlib import Path

TIMEOUT = 30.0


def format_c(source: str | Path) -> bool:
    """Formate `source` en place avec c_formatter_42. Renvoie False si le formatage échoue
    (le fichier est alors laissé tel quel)."""
    try:
        proc = subprocess.run(
            ["c_formatter_42", str(source)],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            timeout=TIMEOUT,
        )
    except FileNotFoundError:
        raise RuntimeError("c_formatter_42 introuvable : active le venv (pip install -r requirements.txt)")
    except subprocess.TimeoutExpired:
        return False
    return proc.returncode == 0
