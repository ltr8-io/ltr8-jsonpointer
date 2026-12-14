"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the formats below, the README's table of families against the files, and
that the suite and the disputed cases are as ``write_cases.py`` writes them. Exits 1 on any fault,
naming each.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer: it is how a copy with planted faults is checked.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ltr8cases as lc  # noqa: E402
import write_cases  # noqa: E402


def tokens(v):
    """An array of tokens, each a text value: a token holding a lone surrogate is written as its
    code points, which only a value to write refused for it holds."""
    if not isinstance(v, list):
        return "no array of tokens"
    for token in v:
        if not isinstance(token, str) and not lc.is_code_points(token):
            return "a token that is no text"
        fault = lc.text_fault(token)
        if fault:
            return f"a token that is {fault}"
    return None


INDEX = lc.an_object(
    {"after_last": lc.a_bool, "array_index": lc.a_bool, "value": lc.an_int()},
    optional=frozenset({"value"}),
)


def index(v):
    fault = INDEX(v)
    if fault:
        return fault
    if "value" in v and not v["array_index"]:
        return "a value for a token that is no array index"
    if v["after_last"] and v["array_index"]:
        return "a token both an array index and -"
    return None


LENGTHS = dict.fromkeys(write_cases.LENGTHS, lc.an_int(-lc.LARGEST))
LIMITED = {
    "options": LENGTHS,
    "constraints": frozenset(LENGTHS),
    "defaults": frozenset({"max_length"}),
    "options_refused": True,
}
POINTER = {"START": True, "ESCAPE": True, "ENCODING": True}
SPEC = lc.Spec(
    {
        "pointer": lc.Format(
            "pointer",
            writes=True,
            octets=True,
            written=True,
            reasons=POINTER,
            value=tokens,
            **LIMITED,
        ),
        "fragment": lc.Format(
            "fragment",
            writes=True,
            octets=True,
            written=True,
            reasons={"CHARACTER": True, "PERCENT": True, **POINTER},
            value=tokens,
            **LIMITED,
        ),
        "array-index": lc.Format("array-index", value=index),
    }
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases = args.cases or HERE.parent / "cases"
    lc.main_check(SPEC, cases, None if args.cases else write_cases.families)


if __name__ == "__main__":
    main()
