"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the formats below, the README's table of families against the files, the
README's list of the spellings out of bounds against the cases, and that the suite and the disputed
cases are as ``write_cases.py`` writes them. Each format that writes is given a ``write``, the
checker's own means of a write, to which the shared code holds every ``value`` case both ways. Exits
1 on any fault, naming each: the hub's first, then the shared check's.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer: it is how a copy with planted faults is checked.
"""

from __future__ import annotations

import argparse
import json
import re
import string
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


# The hub's own means of a write, each format's ``write``, which the shared checker holds every
# ``value`` case to, both ways. It is written from the README apart from the writer, which spells a
# text by a scan of its own and by ``urllib.parse.quote``: here a pointer's text is spelled by
# regular expressions and a fragment's by ``str.encode`` over the README's list of the characters
# the production admits, and the defaults are the README's, stated again. The order is the README's:
# the writer's reason first, then the text's length in code points, then the text.
DEFAULT_LENGTHS = {"pointer": (1024, 8192), "fragment": (8192, 65536)}  # max_length: default, most
FRAGMENT_KEEPS = frozenset(string.ascii_letters + string.digits + "-._~!$&'()*+,;=:@/?")
# Options no parser is made with, which no case of a value states: so a ``value`` case that holds
# them is reported, by ``--cases`` too.
NO_PARSER = ("constraint", "options", None)


def as_string(token) -> str | None:
    """A token as a string of its code points, a lone surrogate among them; None where it is no
    text value."""
    if isinstance(token, str):
        return token
    if isinstance(token, list) and all(type(c) is int and 0 <= c <= 0x10FFFF for c in token):
        return "".join(map(chr, token))
    return None


ESCAPES = {"~": "~0", "/": "~1"}


def pointer_text(tokens: list[str]) -> str:
    """Section 3: a ``/`` before each token, and in it each ``~`` and ``/`` escaped."""
    return "".join("/" + re.sub(r"[~/]", lambda m: ESCAPES[m[0]], t) for t in tokens)


def fragment_text(pointer: str) -> str:
    return "".join(c if c in FRAGMENT_KEEPS else "".join(f"%{o:02X}" for o in c.encode())
                   for c in pointer)  # fmt: skip


def hub_write(fmt: str, value, options: dict) -> tuple:
    """What the format made with ``options`` writes for ``value``, by the checker's own means:
    ``("written", text)``, ``("reason", "LONE_SURROGATE")`` or ``("constraint", name, count)``. It
    returns for every value and every options, ``("constraint", "options", None)`` where they make
    no parser or are no object, and raises nothing."""
    if not isinstance(options, dict):
        return NO_PARSER
    default, most = DEFAULT_LENGTHS[fmt]
    least, greatest = options.get("min_length", 0), options.get("max_length", default)
    if not (type(least) is int and type(greatest) is int and 0 <= least <= greatest <= most):
        return NO_PARSER
    if not isinstance(value, list):
        return NO_PARSER
    tokens = [as_string(t) for t in value]
    if None in tokens:
        return NO_PARSER
    if any(0xD800 <= ord(c) <= 0xDFFF for t in tokens for c in t):
        return ("reason", "LONE_SURROGATE")
    text = pointer_text(tokens)
    if fmt == "fragment":
        text = fragment_text(text)
    if len(text) < least:
        return ("constraint", "min_length", len(text))
    if len(text) > greatest:
        return ("constraint", "max_length", len(text))
    return ("written", text)


def write_of(fmt: str):
    """The ``write`` given to the shared checker for ``fmt``."""
    return lambda value, options: hub_write(fmt, value, options)


SPELLING = "the contract's spelling out of bounds:"


def cases_of(cases_dir: Path) -> list[dict]:
    """Every case of the suite's files that parse; a file that is no JSON of a family is the shared
    check's to report."""
    out = []
    for path in lc.family_files(cases_dir) if cases_dir.is_dir() else []:
        try:
            cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
        except (ValueError, KeyError, TypeError):
            continue
        out += [c for c in cases if isinstance(c, dict)] if isinstance(cases, list) else []
    return out


def spelling_faults(cases_dir: Path) -> list[str]:
    """The README's list of the accepted cases whose ``written`` breaks a length of their own,
    against the cases, both ways: an id listed that is no such case, and such a case not listed."""
    readme = cases_dir / "README.md"
    if not readme.is_file():
        return []
    prose = " ".join(readme.read_text(encoding="utf-8").split())
    if SPELLING not in prose:
        return [f"README.md: no list after {SPELLING!r}"]
    listed = re.findall(r"`([^`]+)`", prose.split(SPELLING, 1)[1].split(". A reader", 1)[0])
    found = []
    for case in cases_of(cases_dir):
        written, options = case.get("written"), case.get("options") or {}
        if "value" in case or not isinstance(written, str) or not isinstance(options, dict):
            continue
        default = DEFAULT_LENGTHS.get(case.get("format"), (None,))[0]
        if default is None:
            continue
        least, greatest = options.get("min_length", 0), options.get("max_length", default)
        lengths = isinstance(least, int) and isinstance(greatest, int)
        if lengths and not least <= len(written) <= greatest:
            found.append(case.get("id"))
    faults = [f"README.md: {i} is listed as a spelling out of bounds, and is none" for i in listed
              if i not in found]  # fmt: skip
    faults += [f"README.md: {i}, a spelling out of bounds, is not listed" for i in found
               if i not in listed]  # fmt: skip
    return faults


LENGTHS = dict.fromkeys(write_cases.LENGTHS, lc.an_int(-lc.LARGEST))
LIMITED = {
    "options": LENGTHS,
    "constraints": frozenset(LENGTHS),
    "defaults": frozenset({"max_length"}),
    "options_refused": True,
    # A write takes both lengths, and the README lists no writer's option: version 2 had none.
    "plain_write_options": frozenset(),
    "write_reasons": frozenset({"LONE_SURROGATE"}),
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
            write=write_of("pointer"),
            **LIMITED,
        ),
        "fragment": lc.Format(
            "fragment",
            writes=True,
            octets=True,
            written=True,
            reasons={"CHARACTER": True, "PERCENT": True, **POINTER},
            value=tokens,
            write=write_of("fragment"),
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
    faults = spelling_faults(cases)
    for fault in faults:
        print(fault)
    # The shared check runs whatever the hub's found, so that each fault of either is named.
    # Given the hub's faults, its last line counts them with its own.
    try:
        lc.main_check(SPEC, cases, None if args.cases else write_cases.families, faults)
    except SystemExit as e:
        status = e.code
    else:
        status = 0
    sys.exit(1 if faults or status else 0)


if __name__ == "__main__":
    main()
