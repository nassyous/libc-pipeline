from pathlib import Path

import pytest

from pipeline.tools.formatter import format_c
from pipeline.tools.header import add_header
from pipeline.tools.norm import run_norminette
from pipeline.tools.tester import run_tests

TESTS_DIR = Path(__file__).parent
FIXTURES = TESTS_DIR / "fixtures"
TEST_FILE = TESTS_DIR / "test_strlen.c"


@pytest.mark.parametrize(
    "fixture, expected_stage",
    [
        ("ok.c", None),
        ("not_normed.c", None),
        ("off_by_one.c", "tests"),
        ("forbidden.c", "forbidden"),
        ("infinite_loop.c", "timeout"),
        ("syntax_error.c", "compile"),
        ("wrong_name.c", "link"),
    ],
)
def test_run_tests(fixture, expected_stage, tmp_path):
    result = run_tests(FIXTURES / fixture, TEST_FILE, [], build_dir=tmp_path, timeout=1)
    assert result["stage"] == expected_stage, result["raw_output"]
    assert result["passed"] is (expected_stage is None)


def test_forbidden_allowed_when_whitelisted(tmp_path):
    result = run_tests(FIXTURES / "forbidden.c", TEST_FILE, ["strlen"], build_dir=tmp_path)
    assert result["passed"], result["raw_output"]


def test_off_by_one_reports_failure_line(tmp_path):
    result = run_tests(FIXTURES / "off_by_one.c", TEST_FILE, [], build_dir=tmp_path)
    assert "[FAIL]" in result["raw_output"]


@pytest.mark.parametrize(
    "fixture, expected",
    [
        ("ok.c", True),
        ("not_normed.c", False),
    ],
)
def test_run_norminette(fixture, expected):
    result = run_norminette(FIXTURES / fixture)
    assert result["passed"] is expected, result["raw_output"]


def test_norminette_reports_errors():
    result = run_norminette(FIXTURES / "not_normed.c")
    assert "Error" in result["raw_output"]


def test_header_is_80_columns_and_idempotent(tmp_path):
    source = tmp_path / "my_strlen.c"
    source.write_text((FIXTURES / "ok.c").read_text())
    add_header(source)
    add_header(source)
    lines = source.read_text().splitlines()
    assert all(len(line) == 80 for line in lines[:11])
    assert source.read_text().count("Created:") == 1
    assert run_norminette(source)["passed"]


def test_formatter_fixes_whitespace(tmp_path):
    source = tmp_path / "my_strlen.c"
    source.write_text(
        "#include <stddef.h>\n\nsize_t my_strlen(const char *s) {\n"
        "    size_t i = 0;\n    while (s[i])\n        i++;\n    return i;\n}\n"
    )
    assert format_c(source)
    add_header(source)
    assert run_norminette(source)["passed"], run_norminette(source)["raw_output"]


def test_formatter_keeps_forbidden_structures(tmp_path):
    source = tmp_path / "my_strlen.c"
    source.write_text((FIXTURES / "not_normed.c").read_text())
    format_c(source)
    add_header(source)
    result = run_norminette(source)
    assert not result["passed"]
    assert "FORBIDDEN_CS" in result["raw_output"]
