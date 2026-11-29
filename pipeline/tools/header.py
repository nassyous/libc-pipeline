"""Ajoute le header 42 au code généré, avant le passage de la norminette."""

from datetime import datetime
from pathlib import Path

BORDER = "/* " + "*" * 74 + " */"
EMPTY = "/*" + " " * 76 + "*/"
HEADER_LINES = 11


def _line(text: str, width: int, art: str) -> str:
    """'/*   ' + texte aligné sur `width` + dessin '42' de droite (80 colonnes)."""
    if len(text) > width:
        raise ValueError(f"Trop long pour le header 42 : {text!r} ({len(text)} > {width})")
    return "/*   " + text.ljust(width) + art


def make_header(filename: str, login: str = "pipeline", now: datetime | None = None) -> str:
    date = (now or datetime.now()).strftime("%Y/%m/%d %H:%M:%S")
    lines = [
        BORDER,
        EMPTY,
        "/*" + " " * 56 + ":::      ::::::::   */",
        _line(filename, 51, ":+:      :+:    :+:   */"),
        "/*" + " " * 52 + "+:+ +:+         +:+     */",
        _line(f"By: {login} <{login}@student.42.fr>", 47, "+#+  +:+       +#+        */"),
        "/*" + " " * 48 + "+#+#+#+#+#+   +#+           */",
        _line(f"Created: {date} by {login}", 50, "#+#    #+#             */"),
        _line(f"Updated: {date} by {login}", 49, "###   ########.fr       */"),
        EMPTY,
        BORDER,
    ]
    return "\n".join(lines) + "\n"


def strip_header(code: str) -> str:
    lines = code.splitlines(keepends=True)
    if lines and lines[0].rstrip("\n") == BORDER:
        return "".join(lines[HEADER_LINES:]).lstrip("\n")
    return code.lstrip("\n")


def add_header(source: str | Path, login: str = "pipeline") -> Path:
    """Écrit le header 42 en tête de `source` (remplace l'ancien s'il existe)."""
    source = Path(source)
    body = strip_header(source.read_text())
    source.write_text(make_header(source.name, login) + "\n" + body)
    return source
