"""Agent 3 - outil : compile le code généré, vérifie les symboles, lance les tests."""

import resource
import shutil
import subprocess
from functools import cache
from pathlib import Path

CFLAGS = ["-Wall", "-Wextra", "-Werror"]
SANITIZERS = ["-fsanitize=address,undefined", "-fno-sanitize-recover=all", "-g"]

# Symboles que gcc peut ajouter de lui-même, sans que le code les appelle.
IMPLICIT_SYMBOLS = {"__stack_chk_fail"}

MAX_OUTPUT = 4000
MAX_LINE = 200

ASAN_END = "SUMMARY: "

# Sandbox du binaire de test (le code vient d'un LLM) :
# pas de fichier écrit de plus de 1 Mo, pas de core dump, peu de descripteurs.
# Pas de RLIMIT_AS : ASan réserve des téraoctets de mémoire virtuelle.
FILE_LIMIT = 1 << 20
NOFILE_LIMIT = 64
SANDBOX_ENV = {"PATH": "/usr/bin:/bin", "ASAN_OPTIONS": "detect_leaks=1"}


@cache
def _network_isolation() -> list[str]:
    """`unshare -rn` (namespace réseau vide) si le système le permet, sinon rien."""
    if shutil.which("unshare"):
        probe = subprocess.run(["unshare", "-rn", "true"], capture_output=True)
        if probe.returncode == 0:
            return ["unshare", "-rn"]
    return []


def _limit_resources(cpu_seconds: int) -> None:
    resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds))
    resource.setrlimit(resource.RLIMIT_FSIZE, (FILE_LIMIT, FILE_LIMIT))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_NOFILE, (NOFILE_LIMIT, NOFILE_LIMIT))


def _shorten_line(line: str) -> str:
    if len(line) <= MAX_LINE:
        return line
    return line[:MAX_LINE] + f"[... {len(line) - MAX_LINE} caractères coupés]"


def _clean(output: str) -> str:
    """Coupe les lignes trop longues et le bruit après le résumé ASan/UBSan."""
    lines = []
    for line in output.splitlines():
        lines.append(_shorten_line(line))
        if line.startswith(ASAN_END):
            break
    return "\n".join(lines)


def _run(cmd: list[str], timeout: float | None = None, **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        errors="replace",
        timeout=timeout,
        **kwargs,
    )


def _run_sandboxed(binary: Path, timeout: float) -> subprocess.CompletedProcess:
    cpu = int(timeout) + 1
    return _run(
        [*_network_isolation(), str(binary)],
        timeout=timeout,
        env=SANDBOX_ENV,
        preexec_fn=lambda: _limit_resources(cpu),
    )


def _result(passed: bool, stage: str | None, output: str) -> dict:
    output = _clean(output)
    if len(output) > MAX_OUTPUT:
        output = output[:MAX_OUTPUT] + "\n[... sortie tronquée ...]"
    return {"passed": passed, "stage": stage, "raw_output": output}


def _undefined_symbols(obj: Path) -> set[str]:
    out = _run(["nm", "-u", str(obj)]).stdout
    return {line.split()[-1] for line in out.splitlines() if line.strip()}


def run_tests(
    source: str | Path,
    test_file: str | Path,
    allowed_functions: list[str],
    build_dir: str | Path = "workspace/build",
    timeout: float = 5.0,
) -> dict:
    """Renvoie {passed, stage, raw_output}.

    stage vaut None si tout passe, sinon l'étape qui a échoué :
    "compile", "forbidden", "link", "timeout", "crash" ou "tests".
    """
    source, test_file, build_dir = Path(source), Path(test_file), Path(build_dir)
    build_dir.mkdir(parents=True, exist_ok=True)
    obj = build_dir / f"{source.stem}.o"
    binary = build_dir / f"test_{source.stem}"

    # 1. Compilation seule du code généré.
    #    -O0 -fno-builtin : empêche gcc de remplacer une boucle par un appel
    #    à strlen/memset, ce qui ferait échouer l'anti-triche à tort.
    proc = _run(["gcc", *CFLAGS, "-O0", "-fno-builtin", "-c", str(source), "-o", str(obj)])
    if proc.returncode != 0:
        return _result(False, "compile", proc.stdout)

    # 2. Anti-triche : aucun appel externe hors whitelist.
    forbidden = _undefined_symbols(obj) - set(allowed_functions) - IMPLICIT_SYMBOLS
    if forbidden:
        return _result(
            False,
            "forbidden",
            f"Fonctions interdites utilisées : {', '.join(sorted(forbidden))}\n"
            f"Fonctions autorisées : {', '.join(allowed_functions) or 'aucune'}",
        )

    # 3. Compilation du test avec le code généré et les sanitizers.
    proc = _run(["gcc", *CFLAGS, *SANITIZERS, str(test_file), str(source), "-o", str(binary)])
    if proc.returncode != 0:
        return _result(False, "link", proc.stdout)

    # 4. Exécution dans la sandbox.
    try:
        proc = _run_sandboxed(binary.resolve(), timeout)
    except subprocess.TimeoutExpired as e:
        partial = e.stdout.decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        return _result(False, "timeout", f"Timeout après {timeout}s (boucle infinie ?)\n{partial}")

    if proc.returncode < 0:
        return _result(False, "crash", f"Tué par le signal {-proc.returncode}\n{proc.stdout}")
    if proc.returncode != 0:
        return _result(False, "tests", proc.stdout)
    return _result(True, None, proc.stdout)
