"""Writes the suite's families into ``../cases/`` and its disputed cases into ``../disputed/``.

usage: write_cases.py [--check]

Every answer is computed twice, by two means that share no code. One is this file's scan, written
from the rules ``../cases/README.md`` states: its own UTF-8 decoder and encoder, its own reading of
the fragment's characters, escapes and digits. The other is written from the ABNF of RFC 6901 and
RFC 3986 as regular expressions, with Python's UTF-8 codec and ``urllib.parse``'s
``unquote_to_bytes`` and ``quote``: the verdict, the tokens and the text written, and the reason
and the index too, from where the regular expression stops matching and where the codec stops
decoding. A case is written only where the two agree on all of it; a disagreement stops the
writer, since one of them is wrong.

A write is judged as the read of the text it would write (version 3 of the case format): a writer's
reason first, a token that holds a lone surrogate, then the text's length under the case's options,
counted twice, as the code points of the text both means write and by a sum over the tokens'
characters of what each is written as. A refusal for a length holds its count, the code points of
the text read or of the text the write would have written.

``--check`` writes nothing, and exits 1 if a file differs from what this script would write.
"""

from __future__ import annotations

import random
import re
import sys
import urllib.parse
from collections.abc import Iterator
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ltr8cases as lc  # noqa: E402

LARGEST = 2**53 - 1
LENGTHS = ("min_length", "max_length")
LIMITS = {
    "pointer": (1024, 8192),
    "fragment": (8192, 65536),
}  # max_length: its default, its greatest
SLASH, TILDE, ZERO, ONE, PERCENT, DASH = map(ord, "/~01%-")
HEX = "0123456789abcdefABCDEF"
# RFC 3986 section 3.5's fragment, but for pct-encoded: unreserved, sub-delims, ":", "@", "/", "?".
ADMITTED = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~!$&'()*+,;=:@/?"
# The writer's reason of a token that holds a lone surrogate, which no text of either form spells.
LONE_SURROGATE = "LONE_SURROGATE"


# The rules the README states, as a scan.


def decode_utf8(octets: list[tuple[int, int]]):
    """Octets, each with the place it is written at, as code points each with the place of its
    first octet; or the place of the first octet of the first sequence that is not well-formed
    UTF-8, by the Unicode Standard's Table 3-7."""
    out = []
    k = 0
    while k < len(octets):
        lead, at = octets[k]
        if lead < 0x80:
            out.append((lead, at))
            k += 1
            continue
        if 0xC2 <= lead <= 0xDF:
            more, low, high = 1, 0x80, 0xBF
        elif lead == 0xE0:
            more, low, high = 2, 0xA0, 0xBF
        elif lead == 0xED:
            more, low, high = 2, 0x80, 0x9F
        elif 0xE1 <= lead <= 0xEF:
            more, low, high = 2, 0x80, 0xBF
        elif lead == 0xF0:
            more, low, high = 3, 0x90, 0xBF
        elif 0xF1 <= lead <= 0xF3:
            more, low, high = 3, 0x80, 0xBF
        elif lead == 0xF4:
            more, low, high = 3, 0x80, 0x8F
        else:
            return at
        if k + more >= len(octets):
            return at
        value = lead & (0x3F >> more)
        for n in range(1, more + 1):
            octet = octets[k + n][0]
            if not (low if n == 1 else 0x80) <= octet <= (high if n == 1 else 0xBF):
                return at
            value = value << 6 | octet & 0x3F
        out.append((value, at))
        k += more + 1
    return out


def encode_utf8(c: int) -> list[int]:
    if c < 0x80:
        return [c]
    if c < 0x800:
        return [0xC0 | c >> 6, 0x80 | c & 0x3F]
    if c < 0x10000:
        return [0xE0 | c >> 12, 0x80 | c >> 6 & 0x3F, 0x80 | c & 0x3F]
    return [0xF0 | c >> 18, 0x80 | c >> 12 & 0x3F, 0x80 | c >> 6 & 0x3F, 0x80 | c & 0x3F]


def pointer_layer(decoded: list[tuple[int, int]]):
    """The pointer's own rules over code points, each with its place: a first character other
    than ``/``, then a ``~`` not followed by ``0`` or ``1``, else the tokens, escapes read from the
    left."""
    if not decoded:
        return ("accepted", [])
    if decoded[0][0] != SLASH:
        return ("refused", "START", decoded[0][1])
    for k, (c, at) in enumerate(decoded):
        if c == TILDE and (k + 1 == len(decoded) or decoded[k + 1][0] not in (ZERO, ONE)):
            return ("refused", "ESCAPE", at)
    tokens: list[list[str]] = []
    k = 0
    while k < len(decoded):
        c = decoded[k][0]
        if c == SLASH:
            tokens.append([])
            k += 1
        elif c == TILDE:
            tokens[-1].append("~" if decoded[k + 1][0] == ZERO else "/")
            k += 2
        else:
            tokens[-1].append(chr(c))
            k += 1
    return ("accepted", ["".join(t) for t in tokens])


def scan_pointer(units: list[int], octets: bool = False):
    """The text: its code points, or its octets as UTF-8, then the pointer."""
    if octets:
        decoded = decode_utf8([(o, i) for i, o in enumerate(units)])
        if isinstance(decoded, int):
            return ("refused", "ENCODING", decoded)
    else:
        for i, c in enumerate(units):
            if lc.is_surrogate(c):
                return ("refused", "ENCODING", i)
        decoded = [(c, i) for i, c in enumerate(units)]
    return pointer_layer(decoded)


def scan_fragment(units: list[int]):
    """The fragment: its grammar, then its octets as UTF-8, then the pointer. Octets read as a
    fragment are its characters, every one of which beyond ASCII the grammar refuses."""
    octets = []
    i = 0
    while i < len(units):
        c = units[i]
        if c == PERCENT:
            digits = units[i + 1 : i + 3]
            if len(digits) < 2 or not all(d < 0x80 and chr(d) in HEX for d in digits):
                return ("refused", "PERCENT", i)
            octets.append((int(chr(digits[0]) + chr(digits[1]), 16), i))
            i += 3
        elif c < 0x80 and chr(c) in ADMITTED:
            octets.append((c, i))
            i += 1
        else:
            return ("refused", "CHARACTER", i)
    decoded = decode_utf8(octets)
    if isinstance(decoded, int):
        return ("refused", "ENCODING", decoded)
    return pointer_layer(decoded)


def code_point_length(octets: bytes) -> int:
    """The code points octets decode to: each well-formed character one, and each maximal subpart
    of an ill-formed sequence one, the one U+FFFD the Unicode Standard's section 3.9 puts in its
    place, by Table 3-7."""
    count = 0
    k = 0
    while k < len(octets):
        lead = octets[k]
        k += 1
        count += 1
        if 0xC2 <= lead <= 0xDF:
            ranges = [(0x80, 0xBF)]
        elif 0xE0 <= lead <= 0xEF:
            ranges = [
                (0xA0 if lead == 0xE0 else 0x80, 0x9F if lead == 0xED else 0xBF),
                (0x80, 0xBF),
            ]
        elif 0xF0 <= lead <= 0xF4:
            second = (0x90 if lead == 0xF0 else 0x80, 0x8F if lead == 0xF4 else 0xBF)
            ranges = [second, (0x80, 0xBF), (0x80, 0xBF)]
        else:
            ranges = []
        for low, high in ranges:
            if k == len(octets) or not low <= octets[k] <= high:
                break
            k += 1
    return count


def scan_length(fmt: str, options: dict, points: int) -> str | None:
    """The option a text of as many code points breaks."""
    if points < options.get("min_length", 0):
        return "min_length"
    return "max_length" if points > options.get("max_length", LIMITS[fmt][0]) else None


def builds(fmt: str, options: dict) -> bool:
    """Whether a parser is made with the options: whether they admit a text."""
    default, greatest = LIMITS[fmt]
    return 0 <= options.get("min_length", 0) <= options.get("max_length", default) <= greatest


def spelled_length(fmt: str, tokens: list[str]) -> int:
    """The code points of the text a write spells for ``tokens``, summed over their characters
    without spelling it: a separator one, ``~`` and ``/`` two each as ``~0`` and ``~1``, and in a
    fragment each other character the production does not admit three for each of its octets."""
    count = 0
    for token in tokens:
        count += 1
        for ch in token:
            if ch in "~/":
                count += 2
            elif fmt == "pointer" or ch in ADMITTED:
                count += 1
            else:
                count += 3 * len(encode_utf8(ord(ch)))
    return count


def scan_text_written(tokens: list[str]) -> str:
    out = []
    for token in tokens:
        out.append("/")
        for ch in token:
            out.append("~0" if ch == "~" else "~1" if ch == "/" else ch)
    return "".join(out)


def scan_fragment_written(tokens: list[str]) -> str:
    out = []
    for ch in scan_text_written(tokens):
        for octet in encode_utf8(ord(ch)):
            out.append(chr(octet) if octet < 0x80 and chr(octet) in ADMITTED else f"%{octet:02X}")
    return "".join(out)


def scan_index(units: list[int]) -> dict:
    """Section 4's array-index: "0", or digits not led by "0"; its value up to 2^53 - 1; and "-"."""
    digits = all(0x30 <= c <= 0x39 for c in units)
    is_index = bool(units) and digits and (units[0] != 0x30 or len(units) == 1)
    answer = {"after_last": units == [DASH], "array_index": is_index}
    if is_index:
        value = 0
        for c in units:
            value = value * 10 + c - 0x30
        if value <= LARGEST:
            answer["value"] = value
    return answer


# The same answers from the ABNF, Python's UTF-8 codec and urllib.parse.

# RFC 6901 section 3: json-pointer = *( "/" reference-token ), reference-token = *( unescaped /
# escaped ), unescaped = %x00-2E / %x30-7D / %x7F-10FFFF, escaped = "~" ( "0" / "1" ).
POINTER = re.compile(r"(?:/(?:[\x00-\x2e\x30-\x7d\x7f-\U0010ffff]|~[01])*)*")
# RFC 3986 section 3.5: fragment = *( pchar / "/" / "?" ); pchar = unreserved / pct-encoded /
# sub-delims / ":" / "@".
FRAGMENT = re.compile(r"(?:[A-Za-z0-9\-._~!$&'()*+,;=:@/?]|%[0-9A-Fa-f]{2})*")
# RFC 6901 section 4: array-index = %x30 / ( %x31-39 *(%x30-39) ).
ARRAY_INDEX = re.compile(r"0|[1-9][0-9]*")


def derive_layer(text: str, where: list[int]):
    """Where the ABNF stops matching: at the start, the first character is no "/"; elsewhere, a
    "~" no "0" or "1" follows. The tokens split at "/", "~1" read before "~0" (section 4)."""
    stop = POINTER.match(text).end()
    if stop == len(text):
        return ("accepted", [t.replace("~1", "/").replace("~0", "~") for t in text.split("/")[1:]])
    if stop == 0:
        assert text[0] != "/"
        return ("refused", "START", where[0])
    assert text[stop] == "~", text
    return ("refused", "ESCAPE", where[stop])


def derive_pointer(text: str | None = None, octets: bytes | None = None):
    if octets is not None:
        try:
            text = octets.decode("utf-8")
        except UnicodeDecodeError as e:
            return ("refused", "ENCODING", e.start)
        return derive_layer(text, [len(text[:i].encode("utf-8")) for i in range(len(text) + 1)])
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as e:
        return ("refused", "ENCODING", e.start)
    return derive_layer(text, list(range(len(text) + 1)))


def derive_fragment(text: str):
    stop = FRAGMENT.match(text).end()
    if stop != len(text):
        return ("refused", "PERCENT" if text[stop] == "%" else "CHARACTER", stop)
    octets = urllib.parse.unquote_to_bytes(text)
    places = [m.start() for m in re.finditer(r"%[0-9A-Fa-f]{2}|.", text, re.DOTALL)]
    assert len(places) == len(octets)
    try:
        decoded = octets.decode("utf-8")
    except UnicodeDecodeError as e:
        return ("refused", "ENCODING", places[e.start])
    where = [places[len(decoded[:i].encode("utf-8"))] for i in range(len(decoded))]
    return derive_layer(decoded, [*where, len(text)])


def derive_text_written(tokens: list[str]) -> str:
    return "".join("/" + t.replace("~", "~0").replace("/", "~1") for t in tokens)


def derive_fragment_written(tokens: list[str]) -> str:
    # quote keeps letters, digits and "_.-~" always; the rest of the fragment's characters are named.
    return urllib.parse.quote(derive_text_written(tokens), safe="!$&'()*+,;=:@/?")


def derive_index(text: str) -> dict:
    answer = {"after_last": text == "-", "array_index": ARRAY_INDEX.fullmatch(text) is not None}
    if answer["array_index"] and int(text) <= LARGEST:
        answer["value"] = int(text)
    return answer


# Cases


class Writer:
    def __init__(self):
        self.families: list[lc.Family] = []
        self.disputed: dict[str, list[dict]] = {}
        self.counters: dict[str, int] = {}

    def family(self, name: str, about: str) -> list[dict]:
        cases: list[dict] = []
        self.families.append(lc.Family(name, about, cases))
        return cases

    def next_id(self, family: str, group: str) -> str:
        key = f"{family}.{group}"
        self.counters[key] = self.counters.get(key, 0) + 1
        return f"{key}.{self.counters[key]}"

    def refused(self, cases, family: str, group: str, fmt: str, options: dict) -> None:
        """A case of options no parser is made with."""
        if builds(fmt, options):
            raise SystemExit(f"{fmt} {options}: options that make a parser")
        case = {"id": self.next_id(family, group), "format": fmt, "options": options}
        cases.append({**case, "refused": {"options": True}})

    def read(
        self,
        cases,
        family: str,
        group: str,
        fmt: str,
        text=None,
        octets: bytes | None = None,
        options: dict | None = None,
    ):
        """A case reading ``text``, a string or a list of code points, or ``octets``."""
        if octets is not None:
            units = list(octets)
            try:
                octets.decode("utf-8")
                raise SystemExit(f"{octets!r} is UTF-8 of a text, which is written as input")
            except UnicodeDecodeError:
                pass
            # A fragment's octets are its characters; one beyond ASCII is no character it admits.
            as_text = octets.decode("latin-1")
        else:
            units = lc.code_points(text)
            as_text = "".join(map(chr, units))
        if fmt == "pointer":
            scanned = scan_pointer(units, octets is not None)
            derived = derive_pointer(as_text) if octets is None else derive_pointer(octets=octets)
        elif fmt == "fragment":
            scanned = scan_fragment(units)
            derived = derive_fragment(as_text)
        else:
            scanned = ("accepted", scan_index(units))
            derived = ("accepted", derive_index(as_text))
        if scanned != derived:
            raise SystemExit(
                f"{fmt} {text!r} {octets!r}: the scan answers {scanned}, the ABNF {derived}"
            )
        case = {"id": self.next_id(family, group), "format": fmt}
        if options:
            if not builds(fmt, options):
                raise SystemExit(f"{fmt} {options}: a text read under options that make no parser")
            case["options"] = options
        broken = None
        if fmt in LIMITS:
            counted = code_point_length(octets) if octets is not None else len(units)
            decoded = octets.decode("utf-8", "replace") if octets is not None else as_text
            if counted != len(decoded):
                raise SystemExit(
                    f"{fmt}: {counted} code points counted, and {len(decoded)} decoded"
                )
            broken = scan_length(fmt, options or {}, counted)
        if octets is not None:
            case["octets"] = octets.hex()
        else:
            case["input"] = lc.text(text)
        if broken:
            if family != "choice-length-limit":
                raise SystemExit(f"{case['id']}: a text past the limit, in a family not of it")
            case["refused"] = {"constraint": broken, "count": counted}
        elif scanned[0] == "refused":
            case["refused"] = {"reason": scanned[1], "index": scanned[2]}
            if fmt == "fragment" and octets is None:
                # A reader may read a fragment's input as its UTF-8 octets; the index agrees in both
                # units only because no refusal falls after the first character beyond ASCII.
                beyond = next((i for i, c in enumerate(units) if c > 0x7F), len(units))
                assert scanned[2] <= beyond, (text, scanned)
        else:
            assert fmt != "fragment" or all(c <= 0x7F for c in units), text
            case["accepted"] = scanned[1]
            if fmt != "array-index":
                case["written"] = self.written(fmt, scanned[1])
                again = (scan_pointer if fmt == "pointer" else scan_fragment)(
                    lc.code_points(case["written"])
                )
                assert again == scanned, (text, again)
                if fmt == "pointer":
                    assert case["written"] == as_text, text
        self.add(cases, family, case)
        return case

    def write(
        self,
        cases,
        family: str,
        group: str,
        fmt: str,
        tokens: list[str],
        options: dict | None = None,
    ):
        """A case writing ``tokens`` under ``options``: a writer's reason first, then the text's
        length, then the text, which both forms of the scan read back as the same tokens."""
        case = {"id": self.next_id(family, group), "format": fmt}
        if options:
            if not builds(fmt, options):
                raise SystemExit(
                    f"{fmt} {options}: a value written under options that make no parser"
                )
            case["options"] = options
        case["value"] = [lc.text(token) for token in tokens]
        lone = any(lc.is_surrogate(ord(c)) for token in tokens for c in token)
        try:
            "".join(tokens).encode("utf-8")
            encodes = True
        except UnicodeEncodeError:
            encodes = False
        if lone == encodes:
            raise SystemExit(f"{fmt} {tokens!r}: the scan and Python's codec disagree on its text")
        if lone:
            # No text of either form spells a lone surrogate, so the write is refused for it before
            # any length is judged: there is no text to count.
            case["refused"] = {"reason": LONE_SURROGATE}
            self.add(cases, family, case)
            return
        text = self.written(fmt, tokens)
        count = len(lc.code_points(text))
        if count != spelled_length(fmt, tokens):
            raise SystemExit(f"{fmt} {tokens!r}: {count} code points written, and summed otherwise")
        broken = scan_length(fmt, options or {}, count)
        if broken:
            if family != "choice-length-limit":
                raise SystemExit(f"{case['id']}: a write past the limit, in a family not of it")
            case["refused"] = {"constraint": broken, "count": count}
            self.add(cases, family, case)
            return
        case["written"] = text
        parsed = (scan_pointer if fmt == "pointer" else scan_fragment)(lc.code_points(text))
        assert parsed == ("accepted", list(tokens)), (tokens, parsed)
        self.add(cases, family, case)

    @staticmethod
    def written(fmt: str, tokens: list[str]) -> str:
        if fmt == "pointer":
            ours, theirs = scan_text_written(tokens), derive_text_written(tokens)
        else:
            ours, theirs = scan_fragment_written(tokens), derive_fragment_written(tokens)
        if ours != theirs:
            raise SystemExit(f"{fmt} {tokens!r}: the scan writes {ours!r}, Python {theirs!r}")
        return ours

    def add(self, cases, family: str, case: dict) -> None:
        dispute = DISPUTES.get(case["id"])
        if dispute:
            case["dispute"] = dispute
            self.disputed.setdefault(family, []).append(case)
        else:
            cases.append(case)


# Ids of cases a port and the suite disagree on, each with what each side answers. Empty: no port
# disputes a case.
DISPUTES: dict[str, str] = {}


def families() -> tuple[list[lc.Family], list[lc.Family]]:
    w = Writer()
    rfc_examples(w)
    grammar(w)
    escapes(w)
    first_fault(w)
    beyond_ascii(w)
    choice_lone_surrogates(w)
    octets(w)
    fragment_grammar(w)
    fragment_spellings(w)
    fragment_escapes(w)
    percent_utf8(w)
    choice_fragment_input(w)
    array_index(w)
    choice_array_index_bound(w)
    writes(w)
    module_tables(w)
    sampled(w)
    choice_length_limit(w)
    host_patterns(w)
    hold_default_lengths([c for f in w.families for c in f.cases])
    disputed = [lc.Family(name, f"The cases of {name} on which a port and the suite disagree.", cases)
                for name, cases in w.disputed.items()]  # fmt: skip
    return w.families, disputed


def host_patterns(w: Writer) -> None:
    cases = w.family(
        "host-patterns",
        "Texts that a host's pattern or its reader of an integer takes, and the grammars do not: a"
        " line's end after a token, where a pattern's $ may match, digits of other scripts after"
        " ASCII's, and a line's end within a pointer, which is a character as any other.",
    )
    for text in ["0\n", "10\n", "1\r", "0\r\n", "10\u2028", "1\n2", "a\n1", "\n1", "1\t", "1\u00a0",
                 "1\0", "1\u0660", "10\uff11", "1\u00b2", "\u00b2", "\u0661\u0662", "1\U0001d7ce",
                 "1_0", "0b1", "-\n", "\n-"]:  # fmt: skip
        w.read(cases, "host-patterns", "index", "array-index", text)
    for text in ["/a\n", "/\n", "\n", "/%41\n", "/a\r\n", "/a\nb", "/%4\n", "/%1\u0661", "/%\uff11a",
                 "/%\u0661\u0662", "/%4_", "/%+a", "/% a", "/%a "]:  # fmt: skip
        w.read(cases, "host-patterns", "fragment", "fragment", text)
    for text in ["/a\n", "/a\nb", "/a\n/b", "/\r\n", "/a\u2028b/c", "/a\u0085", "a\n/b", "\n", "/a\nb~",
                 "/\n~2", "/~\n", "/~0\n~1\n", "/a~\n0"]:  # fmt: skip
        w.read(cases, "host-patterns", "pointer", "pointer", text)


# RFC 6901 section 5's table, each text as the JSON string's value, and section 6's, each without
# the "#" that separates the fragment from the rest of a URI.
SECTION_5 = ["", "/foo", "/foo/0", "/", "/a~1b", "/c%d", "/e^f", "/g|h", "/i\\j", '/k"l', "/ ", "/m~0n"]  # fmt: skip
SECTION_6 = ["", "/foo", "/foo/0", "/", "/a~1b", "/c%25d", "/e%5Ef", "/g%7Ch", "/i%5Cj", "/k%22l",
             "/%20", "/m~0n"]  # fmt: skip


def rfc_examples(w: Writer) -> None:
    cases = w.family(
        "rfc-examples",
        "RFC 6901's examples: section 5's pointers and section 6's"
        " fragments read to their tokens and written back, and section 4's ~01.",
    )
    for text in SECTION_5:
        w.read(cases, "rfc-examples", "section-5", "pointer", text)
    for text in SECTION_6:
        w.read(cases, "rfc-examples", "section-6", "fragment", text)
    # The rows of the two tables name the same tokens, which each form writes as its row.
    for text, fragment in zip(SECTION_5, SECTION_6, strict=True):
        assert scan_pointer(lc.code_points(text)) == scan_fragment(lc.code_points(fragment))
        tokens = scan_pointer(lc.code_points(text))[1]
        w.write(cases, "rfc-examples", "section-5-written", "pointer", tokens)
        w.write(cases, "rfc-examples", "section-6-written", "fragment", tokens)
    w.read(cases, "rfc-examples", "section-4", "pointer", "/~01")
    w.write(cases, "rfc-examples", "section-4-written", "pointer", ["~1"])


def grammar(w: Writer) -> None:
    cases = w.family(
        "grammar",
        "Section 3's grammar: the empty pointer, empty tokens, each escape, and"
        " every ASCII character in a token, before the first separator and after a ~.",
    )
    for text in ["", "/", "//", "///", "/a", "/a/", "/a//b", "//a", "/a/b/c", "/0", "/-",
                 "/~0", "/~1", "/~01", "/~10", "/~0~1", "/~1~0", "/~00", "/~11", "/~0/~1",
                 "a", "0", "~", "~0", "~1", " /", "a/b", "\\/a", ".", "./a",
                 "/~", "/a~", "/~2", "/~/", "/~~", "/~~0", "/~0~", "/a/~", "/a~1b~", "/a/b~"]:  # fmt: skip
        w.read(cases, "grammar", "productions", "pointer", text)
    for c in range(128):
        ch = chr(c)
        w.read(cases, "grammar", "in-token", "pointer", f"/a{ch}b")
        w.read(cases, "grammar", "first", "pointer", f"{ch}/a")
        w.read(cases, "grammar", "after-tilde", "pointer", f"/~{ch}")


def escapes(w: Writer) -> None:
    cases = w.family(
        "escapes",
        "Every token of up to three of ~, 0, 1, / and a, so that each escape"
        " meets each of its neighbours, ~01 among them, read from the left.",
    )
    for n in range(4):
        for parts in _product("~01/a", n):
            w.read(cases, "escapes", f"length-{n}", "pointer", "/" + "".join(parts))


def _product(alphabet, n):
    if n == 0:
        yield ()
        return
    for head in alphabet:
        for rest in _product(alphabet, n - 1):
            yield (head, *rest)


def first_fault(w: Writer) -> None:
    cases = w.family(
        "first-fault",
        "Texts with two faults, refused for the first in text order of the"
        " lowest layer: the fragment's grammar, then the encoding, then the pointer.",
    )
    # Pointer text: a start of "/" or "a", then two places each holding nothing or a fault.
    faults = ["", "~2", "~", [0xD800], [0xDC00]]
    for start in "/a":
        for first in faults:
            for second in faults:
                cps = [ord(start), ord("x"), *lc.code_points(first), ord("y"), ord("/"),
                       *lc.code_points(second), ord("z")]  # fmt: skip
                if first == second == "":
                    continue
                w.read(cases, "first-fault", "text", "pointer", cps)
    # Pointer octets.
    faults_octets = [b"", b"~2", b"\xff", b"\xc3", b"\xed\xa0\x80"]
    for start in b"/a":
        for first in faults_octets:
            for second in faults_octets:
                # At least one fault is no UTF-8; the pairs that are UTF-8 are the text's, above.
                if first in (b"", b"~2") and second in (b"", b"~2"):
                    continue
                data = bytes([start]) + b"x" + first + b"y/" + second + b"z"
                w.read(cases, "first-fault", "octets", "pointer", octets=data)
    # Fragment: a start of "/", "a" or "%61", then two places each holding nothing or a fault.
    faults_fragment = ["", " ", "%G", "%80", "%7E2"]
    for start in ["/", "a", "%61"]:
        for first in faults_fragment:
            for second in faults_fragment:
                if first == second == "":
                    continue
                w.read(cases, "first-fault", "fragment", "fragment", f"{start}x{first}y/{second}z")
    for text in ["/%80 ", "/%80%", "/%80%G", "/~2%80", "a%80", "/~2 ", "/%7E2%", "a~", "/%C3/%", "/%C3/~",
                 "/%7E", "/%7E%80", "%61%80", "a%"]:  # fmt: skip
        w.read(cases, "first-fault", "fragment-more", "fragment", text)


# Code points beyond ASCII: each end of each UTF-8 length, the surrogates' neighbours, the ends of
# the planes, characters other software treats as space, line breaks, separators or tildes, and
# digits of other scripts.
BEYOND = [0x80, 0x85, 0xA0, 0xE9, 0x301, 0x661, 0x7FF, 0x800, 0x2028, 0x2215, 0x4E2D, 0xD7FF, 0xE000,
          0xFEFF, 0xFF0F, 0xFF5E, 0xFFFD, 0xFFFF, 0x10000, 0x1F600, 0x10FFFF]  # fmt: skip


def beyond_ascii(w: Writer) -> None:
    cases = w.family(
        "beyond-ascii",
        "Characters beyond ASCII and beyond the Basic Multilingual Plane: in"
        " a pointer each stands for itself, in a fragment each is refused unless"
        " percent-encoded as UTF-8, and none is a digit of an array index.",
    )
    for c in BEYOND:
        ch = chr(c)
        for text in [f"/a{ch}b", f"{ch}/", f"/~{ch}", f"/{ch}~", f"/{ch}{ch}/~x", f"/{ch}/{ch}"]:
            w.read(cases, "beyond-ascii", "pointer", "pointer", text)
    for c in BEYOND:
        ch = chr(c)
        encoded = "".join(f"%{o:02X}" for o in ch.encode("utf-8"))
        for text in [f"/a{ch}", f"/{encoded}", f"/{encoded.lower()}", f"/{encoded}~", f"/{encoded}/{ch}"]:  # fmt: skip
            w.read(cases, "beyond-ascii", "fragment", "fragment", text)
    # A lone surrogate is a character beyond ASCII, which the fragment's grammar refuses first.
    for cps in [[SLASH, 0xD800], [0xDC00], [SLASH, ord("~"), 0xDBFF], [SLASH, ord("a"), 0xDFFF, ord(" ")]]:  # fmt: skip
        w.read(cases, "beyond-ascii", "fragment-surrogate", "fragment", cps)
    for text in ["\u0660", "\u0661", "\u06f1", "\u0967", "\uff10", "\uff11", "\U0001d7ce", "\U0001d7cf",
                 "\u00b9", "\u2460", "1\u0301", "\u2212" + "1", "\ufe63", "\uff0d", "1\u200b"]:  # fmt: skip
        w.read(cases, "beyond-ascii", "index", "array-index", text)
    for cps in [[0xD800], [ord("1"), 0xDC00], [0xDBFF, ord("0")]]:
        w.read(cases, "beyond-ascii", "index-surrogate", "array-index", cps)
    # Each octet that begins a character, in a pointer that is one and in one refused after it.
    for pair in lead_characters():
        encoded = percent(pair.encode())
        w.read(cases, "beyond-ascii", "pointer-lead", "pointer", f"/a{pair}/b")
        w.read(cases, "beyond-ascii", "pointer-lead", "pointer", f"/a{pair}~")
        w.read(cases, "beyond-ascii", "fragment-lead", "fragment", f"/a{encoded}/b")
        w.read(cases, "beyond-ascii", "fragment-lead", "fragment", f"/a{encoded}~")
        w.read(cases, "beyond-ascii", "index-lead", "array-index", pair)


def choice_lone_surrogates(w: Writer) -> None:
    cases = w.family(
        "choice-lone-surrogates",
        "A lone surrogate in a pointer's text, refused at itself"
        " whatever else is wrong, and in a token to write, refused for LONE_SURROGATE before any"
        " length, though section 3's unescaped range takes in its code point.",
    )
    for s in (0xD800, 0xDBFF, 0xDC00, 0xDFFF):
        for cps in [[s], [SLASH, s], [SLASH, ord("a"), s, ord("b")], [SLASH, ord("a"), s],
                    [SLASH, 0x1F600, s], [SLASH, s, ord("/"), 0x1F600], [ord("a"), s],
                    [SLASH, ord("~"), ord("x"), s], [SLASH, ord("~"), s], [SLASH, s, ord("~")]]:  # fmt: skip
            w.read(cases, "choice-lone-surrogates", "one", "pointer", cps)
    for cps in [[SLASH, 0xDC00, 0xD800], [SLASH, 0xD800, 0xD800], [SLASH, 0xDC00, 0xDC00],
                [SLASH, 0xDBFF, ord("/"), 0xDC00]]:  # fmt: skip
        w.read(cases, "choice-lone-surrogates", "two", "pointer", cps)
    for fmt in ("pointer", "fragment"):
        for tokens in [["a", "\ud800"], ["\udc00"], ["\ud800a"], ["a\udbff", "b"],
                       ["\U0001f600\udc00"], ["\udc00\ud800"], ["", "\udfff"], ["~\ud800/"]]:  # fmt: skip
            w.write(cases, "choice-lone-surrogates", f"{fmt}-value", fmt, tokens)
    # The writer's reason is judged before the lengths: each of these has a text that would break a
    # length, by default or set, were its surrogate a character; and one breaks none.
    for fmt, (n, _) in LIMITS.items():
        for tokens, options in [(["a" * n + "\ud800"], None), (["ab\ud800"], {"max_length": 2}),
                                (["\ud800"], {"max_length": 0}), (["\udc00"], {"min_length": 12}),
                                (["\udc00" * 20], {"min_length": 12, "max_length": 12}),
                                (["\U0001f600" * 3, "\udfff"], {"max_length": 5}),
                                (["a\ud800"], {"max_length": 12})]:  # fmt: skip
            w.write(cases, "choice-lone-surrogates", f"{fmt}-value-first", fmt, tokens, options)


# Octets that are no UTF-8: a continuation alone, leads that begin no sequence, overlong forms,
# encoded surrogates, code points past U+10FFFF, and sequences cut short.
ILL_FORMED = [b"\x80", b"\xbf", b"\xc0\x80", b"\xc1\xbf", b"\xc2", b"\xc2\x41", b"\xe0\x80\x80",
              b"\xe0\x9f\xbf", b"\xed\xa0\x80", b"\xed\xbf\xbf", b"\xe2\x82", b"\xe2\x82\x2f",
              b"\xf0\x80\x80\x80", b"\xf0\x8f\xbf\xbf", b"\xf4\x90\x80\x80", b"\xf5\x80\x80\x80",
              b"\xf0\x9f\x98", b"\xf0\x9f\x98\x41", b"\xf8\x88\x80\x80\x80", b"\xfe", b"\xff",
              b"\xc3\xc3", b"\xe2\x82\xc3"]  # fmt: skip


def leads() -> Iterator[tuple[int, int, int, bytes]]:
    """Each octet that begins a character of two or more, the least and the greatest octet that may
    come second, and the octets that then finish it: the Unicode Standard, Table 3-7."""
    for lead in range(0xC2, 0xF5):
        least, greatest = {0xE0: 0xA0, 0xF0: 0x90}, {0xED: 0x9F, 0xF4: 0x8F}
        after = b"" if lead < 0xE0 else b"\x80" if lead < 0xF0 else b"\x80\x80"
        yield lead, least.get(lead, 0x80), greatest.get(lead, 0xBF), after


def lead_characters() -> Iterator[str]:
    """For each such octet, the first character and the last that it begins."""
    for lead, least, greatest, after in leads():
        first, last = bytes([lead, least]) + after, bytes([lead, greatest]) + b"\xbf" * len(after)
        yield first.decode() + last.decode()


def lead_faults() -> Iterator[bytes]:
    """Each such octet and the octet just below and just above those that may come second: the two
    alone, and with the octets that would finish the character."""
    for lead, least, greatest, after in leads():
        for second in (least - 1, greatest + 1):
            yield bytes([lead, second])
            if after:
                yield bytes([lead, second]) + after


def percent(octets: bytes) -> str:
    return "".join(f"%{o:02X}" for o in octets)


def octets(w: Writer) -> None:
    cases = w.family(
        "octets",
        "Octets that are no UTF-8, read as a pointer's text and as a fragment:"
        " the text refuses the first octet of the first sequence not well-formed, the"
        " fragment the first octet beyond ASCII.",
    )
    for bad in ILL_FORMED:
        for data in [bad, b"/a" + bad + b"b", b"/" + bad + b"/", b"/~2" + bad, b"a" + bad]:
            w.read(cases, "octets", "pointer", "pointer", octets=data)
    for bad in [b"\x80", b"\xc3", b"\xff", b"\xed\xa0\x80"]:
        for data in [b"/" + bad, b"/%" + bad, b"/a b" + bad, b"/%41" + bad]:
            w.read(cases, "octets", "fragment", "fragment", octets=data)

    def add(group: str, *texts: bytes, fmt: str = "pointer") -> None:
        for text in texts:
            w.read(cases, "octets", f"{fmt}.{group}", fmt, octets=text)

    wholes = [c.encode() for c in ("\u00e9", "\u20ac", "\U0001f600")]
    cuts = [b"\xc3", b"\xe2\x82", b"\xf0\x9f\x98"]
    # After a whole character or two beyond ASCII, whose octets the index counts, an octet that
    # continues nothing, one that UTF-8 never has, and a character cut short, where the text ends
    # and before its end.
    for whole in wholes:
        for bad in [b"\xbf", b"\xff", *cuts]:
            add("whole", b"/" + whole + bad, whole + bad + whole, b"/" + whole + b"/" + bad + whole)
        add("whole", b"/\xbf" + whole, b"/" + whole * 2 + b"~0" + whole + b"\xbf")
        # What is no text is refused before a fault of the pointer's own, which stands before it.
        add(
            "whole",
            b"/" + whole + b"~" + whole + b"\xbf",
            whole + b"~2\xbf",
            b"/~2" + whole + b"\xff",
        )
    # An octet from 80 to BF before each octet of a text, and at its end. Between two characters it
    # continues nothing, and within one it stands in the place of the octet that would.
    text = b"/a/" + b"~1".join(wholes) + b"/~0"
    add("added", *(text[:at] + b"\xbf" + text[at:] for at in range(len(text) + 1)))
    # The text ended in each place within a character.
    add("ended", *(b"/a" + w * k + w[:n] for k in (0, 1) for w in wholes for n in range(1, len(w))))
    add("alone", *(bad * n for bad in (b"\x80", b"\xff", b"\xe2") for n in (2, 8)))
    # Past the lengths a host reads at once, eight octets to 64, in ASCII and beyond it.
    for n in (7, 8, 15, 16, 31, 32, 63, 64):
        add("long", b"/" + b"a" * (n - 1) + b"\xbf", b"/a" + wholes[0] * (n // 2 - 1) + b"\xbf")

    # A fragment is judged by its characters first, each an octet, and no octet beyond ASCII is one.
    for whole in wholes:
        add(
            "whole",
            b"/" + whole + b"\xbf",
            b"/a\xbf" + whole,
            b"/%C3" + b"\xbf" + whole,
            fmt="fragment",
        )
    add("percent", b"/%C3%A9\xbf", b"/%C3\xa9", b"/%\xbf", b"/%4\xbf", b"/%\xbf1", fmt="fragment")
    add("percent", b"/%FF\xff", b"/%FF%\xff", b"/~2\xff", b"a\xff", b"/%7E\xbf", fmt="fragment")
    text = b"/a%41~0/"
    add("added", *(text[:at] + b"\xbf" + text[at:] for at in range(len(text) + 1)), fmt="fragment")
    add("alone", b"\x80", b"\xff", b"\xc3", b"\xbf" * 8, fmt="fragment")
    # An octet that begins a character, and one that may not come second after it.
    add("lead", *(b"/a" + bad for bad in lead_faults()))


def fragment_grammar(w: Writer) -> None:
    cases = w.family(
        "fragment-grammar",
        "RFC 3986's fragment: every ASCII character in a token and"
        " before the first separator, and a % not followed by two hexadecimal digits.",
    )
    for c in range(128):
        ch = chr(c)
        w.read(cases, "fragment-grammar", "in-token", "fragment", f"/a{ch}b")
        w.read(cases, "fragment-grammar", "first", "fragment", f"{ch}/a")
    for text in ["%", "/%", "/%4", "/%41%", "/%41%4", "/%G0", "/%0G", "/%g0", "/%%", "/%%41",
                 "/% 1", "/%4/", "/%-1", "/%+1", "/%0x", "/%x0", "/a%", "%/", "%2", "/%4\u00e9",
                 "/%\u0661\u0661", "/%\uff11\uff11", "/%@0", "/%`0", "/%:0", "/%/0"]:  # fmt: skip
        w.read(cases, "fragment-grammar", "percent", "fragment", text)


def fragment_spellings(w: Writer) -> None:
    cases = w.family(
        "fragment-spellings",
        "Every ASCII character percent-encoded, in upper and lower"
        " case, read as itself and written with the fewest encodings, in upper case.",
    )
    for c in range(128):
        w.read(cases, "fragment-spellings", "upper", "fragment", f"/a%{c:02X}")
        if any(d in "abcdef" for d in f"{c:02x}"):
            w.read(cases, "fragment-spellings", "lower", "fragment", f"/a%{c:02x}")
    for text in ["/%61", "%2F%61", "%2fa", "/%7E0", "/~%30", "/%7e%31", "/%21%24%26", "/%3F%40%3A",
                 "/a%20b", "/%25", "/%2525", "/%7Ea", "%2F", "%2F%2F", "/%41%42%43", "/%5B%5D"]:  # fmt: skip
        w.read(cases, "fragment-spellings", "spellings", "fragment", text)


def fragment_escapes(w: Writer) -> None:
    cases = w.family(
        "fragment-escapes",
        "Every token of up to three of ~, %7E, 0, %31 and %2F: an"
        " encoded / separates tokens and an encoded ~ is an escape, read once decoded.",
    )
    for n in range(4):
        for parts in _product(["~", "%7E", "0", "%31", "%2F"], n):
            w.read(cases, "fragment-escapes", f"length-{n}", "fragment", "/" + "".join(parts))


# Each end of each UTF-8 length, and the surrogates' neighbours.
BOUNDS = [0x80, 0x7FF, 0x800, 0xD7FF, 0xE000, 0xFFFF, 0x10000, 0x10FFFF]


def percent_utf8(w: Writer) -> None:
    cases = w.family(
        "percent-utf8",
        "A fragment's percent-encoded octets read as UTF-8: each end of"
        " each length accepted, and each kind of ill-formed sequence refused at the"
        " character that writes its first octet.",
    )
    for c in BOUNDS:
        encoded = "".join(f"%{o:02X}" for o in chr(c).encode("utf-8"))
        for text in [f"/{encoded}", f"/{encoded.lower()}", f"/a{encoded}b/{encoded}"]:
            w.read(cases, "percent-utf8", "well-formed", "fragment", text)
    for bad in ILL_FORMED:
        encoded = "".join(f"%{o:02X}" for o in bad)
        for text in [f"/{encoded}", f"/a{encoded}b", f"{encoded}/", f"/~2{encoded}", f"/{encoded}~"]:  # fmt: skip
            w.read(cases, "percent-utf8", "ill-formed", "fragment", text)
    for bad in lead_faults():
        w.read(cases, "percent-utf8", "lead", "fragment", "/a" + percent(bad))


def choice_fragment_input(w: Writer) -> None:
    cases = w.family(
        "choice-fragment-input",
        "The fragment read without the # that separates it from"
        " the rest of a URI, so that a text beginning with # is refused at it.",
    )
    for text in SECTION_6:
        w.read(cases, "choice-fragment-input", "section-6", "fragment", "#" + text)
    for text in ["##", "#%2F", "http://example.com/doc#/foo", "doc#/foo"]:
        w.read(cases, "choice-fragment-input", "uri", "fragment", text)


def array_index(w: Writer) -> None:
    cases = w.family(
        "array-index",
        "Section 4's array-index, its value and the token -: every ASCII"
        " character as a token, and tokens of digits, signs, points and spaces.",
    )
    for c in range(128):
        w.read(cases, "array-index", "character", "array-index", chr(c))
    for text in ["", "00", "01", "007", "10", "19", "20", "42", "99", "100", "101", "1000", "123456789",
                 "--", "-0", "-1", "+1", "+0", "1.0", "1.", ".1", "1e3", "1E3", " 1", "1 ", "0x1", "0X1",
                 "1a", "a1", "1_000", "1,000", "~0", "~1", "0/", "/0", "0-", "-~", "9" * 15, "1" + "0" * 15]:  # fmt: skip
        w.read(cases, "array-index", "token", "array-index", text)


def choice_array_index_bound(w: Writer) -> None:
    cases = w.family(
        "choice-array-index-bound",
        "Array indexes at and beyond 2^53 - 1: each an index by"
        " section 4's grammar, with a value up to the bound and none beyond it.",
    )
    for text in ["900719925474099", "9007199254740990", "9007199254740991", "9007199254740992",
                 "9007199254740993", "9999999999999999", "10000000000000000", "90071992547409910",
                 "9223372036854775807", "9223372036854775808", "18446744073709551615",
                 "18446744073709551616", "1" + "0" * 100, "4294967295", "4294967296", "2147483648"]:  # fmt: skip
        w.read(cases, "choice-array-index-bound", "bound", "array-index", text)


def writes(w: Writer) -> None:
    cases = w.family(
        "writes",
        "Tokens written as a pointer's text and as a fragment: every ASCII"
        " character as a token, escapes, empty tokens, and characters beyond ASCII.",
    )
    for fmt in ("pointer", "fragment"):
        for c in range(128):
            w.write(cases, "writes", f"{fmt}-character", fmt, [chr(c)])
        for tokens in [[], [""], ["", ""], ["a"], ["a", "b"], ["a/b"], ["~"], ["/"], ["~1"], ["~0"],
                       ["/0"], ["~/"], ["/~"], ["~~//"], ["0", "-"], ["a b"], ["%"], ["%25"], ["#"],
                       ["?:@!$&'()*+,;="], ["\u00e9"], ["e\u0301"], ["\U0001f600"], ["\u0080"],
                       ["\u07ff"], ["\u0800"], ["\uffff"], ["\U00010000"], ["\U0010ffff"],
                       ["\u0000", "\u007f"], ["\u4e2d", "\u6587"], ["", "a", ""], ["a~b/c", "~0~1"]]:  # fmt: skip
            w.write(cases, "writes", fmt, fmt, tokens)


def module_tables(w: Writer) -> None:
    cases = w.family(
        "module-tables",
        "Reads, refusals and writes first stated as one port's test tables, each"
        " answered here as every other case is: no port is the reference.",
    )
    for text in ["", "/", "//", "/a//b/", "/~01", "/~10", "/~0~1~0",
                 "/\u0000\u001f\u007f\u00e9\u20ac\U0001f600 #%?\\\"0-", "a", "a/b", "#/a", " /a", "~0",
                 "/~", "/a~", "/~2", "/~a", "/~/", "/~~0", "/a/~0~", "/~\U0001f600", "a~", "/~x/~y",
                 "/a~1b/c", "/x", "/a~0", "/\u00e9/\u20ac~0/\U0001f600", "/a~\n", "/a~1b/~0/", "/a/b/c",
                 "/a/b", "/a/b/c~1d", "/a~1b//~0", "\u00e9", "/\u20ac~"]:  # fmt: skip
        w.read(cases, "module-tables", "text", "pointer", text)
    for cps in [[SLASH, 0xD800], [SLASH, 0xDC00], [SLASH, 0xD800, ord("a")], [SLASH, 0xDC00, 0xD800],
                [SLASH, 0x1F600, 0xDE00], [0xD800], [ord("a"), 0xD800], [SLASH, ord("~"), ord("x"), 0xDC00]]:  # fmt: skip
        w.read(cases, "module-tables", "text-surrogate", "pointer", cps)
    for data in [b"/\x80", b"/a\xc0\x80", b"/\xc1\xbf", b"/\xe0\x80\x80", b"/\xed\xa0\x80", b"/\xf0\x80\x80\x80",
                 b"/\xf4\x90\x80\x80", b"/\xf5\x80\x80\x80", b"/\xe2\x82", b"/\xe2ab", b"a\xff"]:  # fmt: skip
        w.read(cases, "module-tables", "octets", "pointer", octets=data)
    for text in ["", "#/foo", "#", "/azAZ09-._!$&'()*+,;=:@?", "/%5e", "/%5E", "%2F%61b%63", "/a%2Fb",
                 "%2fa/b", "%2F%2F", "/%7E0", "/~%31", "/%7e%30%31", "/%7E2", "/a%7E", "/~%32",
                 "/%C3%A9%E2%82%AC%F0%9F%98%80", "/ ", '/a"', "/a#b", "/a[", "/\u00e9", "/^", "/%", "/%2",
                 "/%G0", "/%0G", "/a%%41", "/%80", "/a%C3", "/%C3a", "/%E2%82%2F", "/%ED%A0%80", "/%C0%AF",
                 "/%F4%90%80%80", "a%80 ", "a%80%", "a~2%80", "a~2", "%41", "/a%2Fb~0", "/a%20b/~0", "/%31",
                 "/a~1b/%7E0/"]:  # fmt: skip
        w.read(cases, "module-tables", "fragment", "fragment", text)
    w.read(cases, "module-tables", "fragment-surrogate", "fragment", [SLASH, 0xD800])
    for text in ["0", "1", "9", "10", "123456789", "99999999999999999999999", "", "00", "01", "-", "-1", "+1",
                 "1.0", "1e3", " 1", "1 ", "0x1", "a", "\u0661", "\uff11", "1a", "42", "9007199254740991",
                 "9007199254740992", "99999999999999999", "9223372036854775808", "--", "~", "12"]:  # fmt: skip
        w.read(cases, "module-tables", "index", "array-index", text)
    for tokens in [["a/b", "~", ""], ["~1"], ["/0"], ["~/"], ["a/b", "\u00e9\u20ac\U0001f600", "~"],
                   ["abc"], ["a"], ["\U0001f600"], [""], ["a/b", "", "~"]]:  # fmt: skip
        w.write(cases, "module-tables", "pointer-written", "pointer", tokens)
    for tokens in [
        ["a/b", "%", "\u00e9", "\U0001f600", "~", "?:@!"],
        ["a b", "\u00e9", "~/"],
        ["a b", "\u00e9"],
    ]:
        w.write(cases, "module-tables", "fragment-written", "fragment", tokens)


def sampled(w: Writer) -> None:
    cases = w.family(
        "sampled",
        "Pointers and fragments of random tokens, and each with one character"
        " replaced, removed or added at random, seeded so that every run draws the same.",
    )
    rng = random.Random(6901)
    alphabet = ["a", "b", "0", "1", "~", "/", " ", "%", "#", "-", "\u00e9", "\U0001f600", "\u0000", "?"]  # fmt: skip
    mutations = ["~", "/", "0", "1", "2", "a", "%", " ", "#", "\u00e9", "\U0001f600", "%7E", "%2F", "%C3",
                 "%41", "%"]  # fmt: skip
    for fmt in ("pointer", "fragment"):
        for _ in range(75):
            tokens = ["".join(rng.choice(alphabet) for _ in range(rng.randrange(4)))
                      for _ in range(rng.randrange(5))]  # fmt: skip
            text = Writer.written(fmt, tokens)
            if fmt == "fragment":
                text = re.sub(r"%[0-9A-F]{2}", lambda m: m.group(0).lower() if rng.random() < 0.3
                              else m.group(0), text)  # fmt: skip
            w.read(cases, "sampled", f"{fmt}-valid", fmt, text)
            at = rng.randrange(len(text) + 1)
            kind = rng.randrange(3) if text else 2
            add = rng.choice(mutations)
            if kind == 0 and at < len(text):
                changed = text[:at] + add + text[at + 1 :]
            elif kind == 1 and at < len(text):
                changed = text[:at] + text[at + 1 :]
            else:
                changed = text[:at] + add + text[at:]
            w.read(cases, "sampled", f"{fmt}-changed", fmt, changed)


# Characters of two, three and four octets of UTF-8.
WIDE = ("\u00e9", "\u20ac", "\U0001f600")


def plain(n: int) -> str:
    """A pointer of ``n`` ASCII characters, a fragment too."""
    return ("/member/0" * (n // 9 + 1))[:n]


def wide(n: int, character: str) -> str:
    """A pointer of ``n`` code points, all of ``character`` but a ``/``."""
    return "/" + character * (n - 1)


def wide_end(n: int, character: str) -> str:
    """A pointer of ``n`` code points, the last eight characters ``character``."""
    return plain(n - 8) + character * 8


def choice_length_limit(w: Writer) -> None:
    family = "choice-length-limit"
    cases = w.family(
        family,
        "Texts at the length limit and past it, by default, set lower, set higher and to its upper"
        " bound, and below and at a least length, well formed and not, in ASCII and beyond it, a"
        " length being the code points, of octets each maximal subpart of an ill-formed sequence"
        " one; and options that admit nothing.",
    )

    def add(group: str, fmt: str, text, options: dict | None = None) -> None:
        w.read(cases, family, f"{fmt}.{group}", fmt, text, options=options)

    for fmt, (n, greatest) in LIMITS.items():
        for count in (n, n + 1):
            for text in [plain(count), *(wide(count, c) for c in WIDE)]:
                add("default", fmt, text)
        for count in (greatest, greatest + 1):
            for text in [plain(count), *(wide_end(count, c) for c in WIDE)]:
                add("upper-bound", fmt, text, {"max_length": greatest})
        add(
            "upper-bound",
            fmt,
            plain(greatest - 1),
            {"min_length": greatest, "max_length": greatest},
        )
        for count in (11, 12, 13):
            for text in [plain(count), *(wide(count, c) for c in WIDE)]:
                add("set", fmt, text, {"min_length": 12, "max_length": 12})
        for options, text in [({"min_length": 12}, plain(11)), ({"min_length": 12}, plain(12)),
                              ({"min_length": 12}, plain(n + 1)), ({"max_length": 12}, plain(12)),
                              ({"max_length": 12}, plain(13)), ({"max_length": n + 1}, plain(n + 1)),
                              ({"min_length": n}, plain(n))]:  # fmt: skip
            add("set", fmt, text, options)
        # The empty text is a pointer, so a greatest length of 0 admits one.
        for options, text in [({"max_length": 0}, ""), ({"max_length": 0}, "/"), ({"min_length": 0}, ""),
                              ({"min_length": 1}, ""), ({"min_length": 0, "max_length": 0}, "")]:  # fmt: skip
            add("empty", fmt, text, options)
        # What is counted is the text, and not the characters its escapes stand for.
        for text in ["/~0~1~0~1~0a", "/~0~1~0~1~0ab"]:
            add("as-written", fmt, text, {"min_length": 12, "max_length": 12})
        # A text malformed as well, at the limit and past it.
        for count in (n, n + 1):
            for text in ["a" * count, plain(count - 1) + "~", plain(count - 1) + "\0"]:
                add("malformed", fmt, text)
            # A lone surrogate is a code point, and counts one.
            for lone in (0xD800, 0xDC00):
                add("lone-surrogate", fmt, [*map(ord, plain(count - 1)), lone])
        for lones, options in [(12, None), (9, {"min_length": 10}), (9, {"min_length": 11})]:
            add("lone-surrogate", fmt, [SLASH, *[0xDC00] * lones], options or {"max_length": 12})
        for count in (n, n + 1):
            bad = plain(count - 1).encode() + b"\xff"
            w.read(cases, family, f"{fmt}.octets", fmt, octets=bad)
        for options in [{"min_length": -1}, {"max_length": -1}, {"max_length": greatest + 1},
                        {"min_length": 3, "max_length": 2}, {"min_length": 1, "max_length": 0},
                        {"min_length": n + 1}, {"min_length": greatest + 1, "max_length": greatest + 1}]:  # fmt: skip
            w.refused(cases, family, f"{fmt}.refused", fmt, options)
        # A write is held to the length as a read is: the text is past what the default admits.
        w.write(cases, family, f"{fmt}.written", fmt, ["a" * n])

        def octets(text: bytes, options: dict | None = None, fmt: str = fmt) -> None:
            w.read(cases, family, f"{fmt}.octets", fmt, octets=text, options=options)

        # Octets that are no UTF-8, each a maximal subpart and so one, whether or not it begins a
        # character.
        e_acute = "\u00e9".encode()
        for count in (n, n + 1):
            octets(plain(count - 1).encode() + b"\xbf")
            octets(b"/" + b"\xbf" * (count - 1))
            octets(plain(count - 51).encode() + e_acute * 50 + b"\xbf")
        for count in (11, 12, 13):
            for text in [plain(count - 1).encode() + b"\xbf", plain(count - 2).encode() + e_acute + b"\xbf",
                         b"\xbf" * count]:  # fmt: skip
                octets(text, {"min_length": 12, "max_length": 12})

        # Characters cut short, each one maximal subpart of two or three octets and so one code
        # point, at the limit and past it.
        for count in (n, n + 1):
            octets(plain(count - 1).encode() + b"\xe2\x82")
            octets(b"/" + b"\xf0\x9f\x98" * (count - 1))
        for count in (11, 12, 13):
            octets(b"/" + b"\xe2\x82" * (count - 1), {"min_length": 12, "max_length": 12})

    encoded = "/" + "%41" * 2730 + "a"
    for text in [encoded, encoded + "a", "/" + "%C3%A9" * 1366]:
        add("as-written", "fragment", text)
    for text in ["/%41%41%C3%A9", "/%41%41%C3%A9a", "/%41%41%80", "/%41 "]:
        add("as-written", "fragment", text, {"min_length": 13})
    # Each octet that begins a character is counted, with those that follow it, as one code point.
    every = "/" + "".join(lead_characters())
    for n in (len(every), len(every) - 1):
        add("lead", "pointer", every, {"max_length": n})
    choice_length_limit_writes(w, cases)


def choice_length_limit_writes(w: Writer, cases: list[dict]) -> None:
    """A write held to the lengths, counted in the code points of the text it would write: at each
    bound, inside it and past it, by default and set, in ASCII, through escapes and encodings, and
    beyond ASCII and beyond U+FFFF, whose text in a fragment is six to twelve times a pointer's."""
    family = "choice-length-limit"

    def put(group: str, fmt: str, tokens: list[str], options: dict | None = None) -> None:
        w.write(cases, family, f"{fmt}.{group}", fmt, tokens, options)

    def ascii(count: int) -> list[str]:
        """One token whose text is ``count`` code points, a separator and letters."""
        return ["a" * (count - 1)]

    for fmt, (n, greatest) in LIMITS.items():
        # By default, at the bound and inside it; past it is the group written.
        for count in (n - 1, n):
            put("write-default", fmt, ascii(count))
        for count in (greatest, greatest + 1):
            put("write-upper-bound", fmt, ascii(count), {"max_length": greatest})
        for options in [
            {"max_length": 12},
            {"min_length": 12},
            {"min_length": 12, "max_length": 12},
        ]:
            for count in (11, 12, 13):
                put("write-set", fmt, ascii(count), options)
        # Many tokens: each separator counts.
        for options in [{"max_length": 12}, {"min_length": 12}]:
            for count in (11, 12, 13):
                put("write-set", fmt, [""] * (count - 2) + ["a"], options)
        for tokens, options in [([], {"max_length": 0}), ([""], {"max_length": 0}),
                                ([], {"min_length": 1}), ([""], {"min_length": 1}),
                                ([], {"min_length": 0, "max_length": 0})]:  # fmt: skip
            put("write-empty", fmt, tokens, options)
        # What is counted is the text written, its escapes two each, and not the token's characters.
        for options in [
            {"max_length": 12},
            {"max_length": 11},
            {"min_length": 12},
            {"min_length": 13},
        ]:
            put("write-as-written", fmt, ["~/~/~a"], options)
        for options in [{"max_length": 4}, {"max_length": 3}, {"min_length": 4}, {"min_length": 5}]:
            put("write-as-written", fmt, ["%", ""], options)
        for options in [{"max_length": 4}, {"max_length": 3}, {"min_length": 5}]:
            put("write-as-written", fmt, [" ~"], options)

    # Beyond ASCII: one code point in a pointer however many units it takes, and in a fragment
    # three code points for each octet of its UTF-8. The same tokens in both forms, at bounds each
    # form sets apart.
    for fmt in LIMITS:
        for tokens, options in [(["\U0001f600\U0001f600"], {"max_length": 3}),
                                (["\U0001f600" * 3], {"max_length": 3}),
                                (["\u00e9\u00e9"], {"max_length": 3}),
                                (["\U0001f600"], {"max_length": 2}), (["\U0001f600"], {"min_length": 3}),
                                (["\U0001f600"], {"max_length": 12}), (["\U0001f600"], {"max_length": 13}),
                                (["\U0001f600"], {"min_length": 13}), (["\U0001f600"], {"min_length": 14}),
                                (["\u00e9"], {"max_length": 2}), (["\u00e9"], {"max_length": 6}),
                                (["\u00e9"], {"min_length": 7}), (["\u20ac"], {"max_length": 9}),
                                (["\u20ac"], {"max_length": 10}), (["\u00e9", "\u20ac", "\U0001f600"],
                                {"min_length": 6, "max_length": 6}), (["\U0001f600" * 700], None),
                                (["\u00e9" * 1365 + "a"], None), (["\u00e9" * 1365 + "ab"], None),
                                (["\U0001f600" * 682 + "abcdefg"], None),
                                (["\U0001f600" * 682 + "abcdefgh"], None),
                                (["\U0001f600" * 1023], None), (["\U0001f600" * 1024], None)]:  # fmt: skip
            put("write-wide", fmt, tokens, options)


def hold_default_lengths(cases: list[dict]) -> dict[str, int]:
    """The contract's A value written again past a default length, for this hub: every constraint
    of a read is a length on the text, so no case is refused for a constraint on the value read,
    and no write again is asked of one; a case that would be one stops the writer. And every
    ``value`` case that sets no ``max_length`` is held to the default by a count of its own, the
    sum over its tokens: refused for ``max_length`` with that count where it breaks the default,
    and not refused for a length where it does not. Answers the longest text so written of each
    format."""
    longest: dict[str, int] = {}
    for case in cases:
        refused = case.get("refused", {})
        if "value" not in case:
            if "constraint" in refused and refused["constraint"] not in LENGTHS:
                raise SystemExit(
                    f"{case['id']}: a constraint on the value read, which no write asks"
                )
            continue
        options = case.get("options", {})
        tokens = ["".join(map(chr, lc.code_points(t))) for t in case["value"]]
        if "max_length" in options or any(lc.is_surrogate(ord(c)) for t in tokens for c in t):
            continue
        fmt = case["format"]
        count = spelled_length(fmt, tokens)
        past = count > LIMITS[fmt][0]
        if past != (refused == {"constraint": "max_length", "count": count}) or (
            not past and refused.get("constraint") == "max_length"
        ):
            raise SystemExit(f"{case['id']}: {count} code points, against the default max_length")
        if "written" in case:
            longest[fmt] = max(longest.get(fmt, 0), count)
    return longest


if __name__ == "__main__":
    lc.main_write(HERE, families)
