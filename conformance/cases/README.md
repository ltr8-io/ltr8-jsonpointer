# The conformance suite

This directory is the conformance suite of ltr8-jsonpointer: cases of texts, octets, tokens and
answers, in JSON, that every port must answer as stated. Each port has one test, its reader, that
reads every file here and checks every case against the library. This README is everything a
reader's author needs. Its first sections are the contract every ltr8 hub's suite shares, held byte
for byte with ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's formats,
values, reasons and families.

A port reads the suite at a hub commit it pins. Until the library moves to its ports, the TSON
implementations, which build it first, read this directory from a sibling checkout.

<!-- common: begin -->
## Discovery

The suite is every regular file in this directory whose name ends in `.json`, matched
case-sensitively, and nothing in its subdirectories. There is no manifest and no order: a reader
lists the directory, reads each such file, and runs every case in it. A file of another name, this
README among them, is no part of the suite. Each of these is a fault: an entry whose name ends in
`.json` that is not a regular file, a directory or a symbolic link among them; a suite of no file;
a suite whose files hold no case.

## A file

A file is ASCII alone: every byte is a printable ASCII character (0x20 to 0x7E) or a line feed
(0x0A), and there is no byte order mark. It is strict JSON (RFC 8259): no object holds a key
twice, no number is `NaN` or `Infinity`, and nothing follows the object but its final line feed.
`null` appears nowhere. A reader's JSON parser may keep the last of a repeated key, so a reader is
not asked to catch one: the hub's own checker does, and a port reads a pinned commit that passed
it.

A file is one JSON object with exactly these keys:

- `family`: a string equal to the file's name without `.json`.
- `about`: a string, one sentence ending in `.`, saying what the family aims at.
- `cases`: an array of cases, possibly empty.

The layout of a file is fixed, so that a port's test may read a file, write it back as text of its
own, and compare the two. A file is these lines, each ended by a line feed:

- `{"family": F, "about": A, "cases": [`, where `F` and `A` are the two strings;
- each case, one a line, each line but the last ended by `,` before its line feed;
- `]}`.

Within a line, `, ` separates the members of an object or an array, `: ` follows a key, and there
is no other space outside a string. The keys of a case, and of a refusal, are in the order this
README lists them; the keys of every other object, `options` and each object within a value, are
in ascending order of their names, compared as ASCII. A number is an integer, written in decimal
digits with `-` before a negative one, no leading zero, no fraction and no exponent, and its
magnitude is at most 9007199254740991 (2^53 - 1): a quantity that can be larger is a string, in the
form the hub's README states. In a string, `"` and `\` are written `\"` and `\\`; backspace, form
feed, line feed, carriage return and tab `\b`, `\f`, `\n`, `\r` and `\t`; every other character
below U+0020 or above U+007E `\uXXXX`, in four lower-case hexadecimal digits, a supplementary
character as the two escapes of its UTF-16 surrogate pair; every other character, `/` among them,
as itself. This is what Python's `json.dumps` writes with `ensure_ascii=True` and its default
separators. A reader's JSON parser decodes every escape alike, and judging a case needs none of
this layout.

## A case

A case is a JSON object with these keys, in this order:

- `id`: a string `FAMILY.NAME`, where `FAMILY` is its file's family and `NAME` matches
  `[a-z0-9-]+(\.[a-z0-9-]+)*`. An id is unique in the whole suite and never reused for another
  case. A reader reports a failure by it.
- `format`: a string, the question asked: one of the formats this README's table lists. A format
  reads a text to a value, writes a value as text, or both.
- `options`: absent, or an object of the options the question is asked under, each named and
  valued as this README's table of options says for the format. An option the object does not
  name is unset. Which reads the question is asked of follows from it (Judging a case).
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly when this README says the format writes;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, one of the format's reasons in this README, and `index`, an integer of
    zero or more. With `input` or `octets`, the port refuses the text with its syntax refusal, of
    that reason, at that index, and `index` is absent exactly where this README says the reason
    names no position. With `value`, the port's writer refuses the value with its refusal of that
    reason, and `index` is absent: a value has no position.
  - `constraint`, a string, the name of the option the value read breaks, as `options` names it,
    or of a rule this README lists for the format: one its parser holds every value to, which no
    option sets. The text is of the format, and the port refuses its value with its constraint
    refusal, naming that option or rule.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that asks only
  whether a text is of it reads no value, and its `accepted` is `true`.
- `written`: a text value, the text the format writes for the value: the value read, for a case
  with `input` or `octets`, or `value`.

## Text values

A text value is a sequence of Unicode code points, written in one of two ways:

- a JSON string, whose escapes the reader's JSON parser decodes. A string never holds a lone
  surrogate, escaped or not; a surrogate pair's escapes denote the one supplementary code point
  they encode.
- exactly when the text holds a lone surrogate (a code point from U+D800 to U+DFFF), a JSON array
  of its code points, each an integer from 0 to 1114111 (0x10FFFF). An array never holds a high
  surrogate directly followed by a low one.

"Exactly when" holds both ways: an array that holds no lone surrogate, the empty array among them,
is a fault, and so is a string that holds a lone surrogate. A port whose string type cannot hold a
lone surrogate declares that it lacks the capability `lone_surrogates` (below).

## Indexes and lengths

An index counts the code points of the text read from its start, the first being 0, a
supplementary character counting as one; the end of the text is its length. Where the input is
`octets`, or a port reads a case's `input` as its UTF-8 octets, the index counts octets instead:
the octet index of the code-point index `i` is the length of the UTF-8 encoding of the text's
first `i` code points. A port whose own index counts another unit, UTF-16 units in Java and
JavaScript or octets in Go and Rust, converts it before comparing. The conversion is exact: an
index stands before a character or at the end, never inside one.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states is another: it counts the value's own unit, which this README names for
the option, and not the text's.

## Judging a case

A case with no `options` is asked of every read the port has for the format: its plain reads and a
parser made with no option. A case with `options` is asked of the parser made with them alone. Of
each, the reader asks the question through every entry point it gives the format: the read that
refuses by raising, each read that answers without raising (an optional, a boolean), and a read of
a range of a larger text where the port has one, the index then counted from the start of the
larger text. It holds each to the case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states
  none. Every other entry point refuses. A port that gives the format no raising read, only a
  boolean or an optional, is held to the verdict alone: the reason, which this README then names
  itself, and the index are checked only where this README says how the port answers them.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming
  the case's option or rule. Every other entry point refuses.
- **Refused, the options.** Building the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every entry point accepts, and the value read equals `accepted` as this README says
  for the format. Where the case holds `written`, the port's writer for the format, given the value
  read, writes exactly that text.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it:
  the text is exactly `written`, or the writer refuses with the reason `refused` names.

Raising anything else, a refusal of another type or reason, or any abnormal end, fails the case.
A case passes when all of this holds. Where this README allows a port another answer, a rule that
names the port's entry in the hub's `docs/differences.md` and allows that and nothing wider, a
reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask that a port may be unable to ask. A case's content marks
each capability it asks, and there are three kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case whose `input` or `written` is an array of code points.
- a writer's reason, named as the reason is: a `value` case refused for that reason. A port whose
  value cannot hold what the writer refuses for that reason lacks it.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other. A declaration that marks no case of the suite
fails the reader, and so does a skip that no declaration marks. No other case is skipped.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Every other family's answers are the standard's.

A case on which a port and the standard, or the suite's own derivation, disagree is not in the
suite. It is in `../disputed/`, laid out as a family's file, each case holding after its other keys
a `dispute`: a string saying what each side answers and the clause of the standard. No reader reads
that directory; it waits for the owner's ruling, and then moves into the suite or out of the hub.

## When the suite and a reader disagree

A reader fails, as a fault of the suite and not as a case, on anything this README does not
describe:

- in the directory: an entry whose name ends in `.json` that is not a regular file; no file; no
  case in any file;
- in a file: a byte that is neither printable ASCII nor a line feed, or a byte order mark; a breach
  of strict JSON, where the reader's parser can tell; `null`; a `family` that is not the file's
  name;
- a key this README does not name, in a file, a case or a refusal; a key it requires that is
  missing; a case holding two of `input`, `octets` and `value`, or two of `refused`, `accepted` and
  `written` where one is allowed;
- a value of the wrong kind: a number that is no integer, a string holding a lone surrogate, an
  array of code points holding none, an `octets` that is no lower-case base16;
- a format, an option, a reason or a constraint this README does not list for the format;
- an id not of the form `FAMILY.NAME` of its file's family, or an id that appears twice.

A fault in a file fails the reader. Whether it goes on to judge that file's well-formed cases is
its own choice; it judges every other file.

## What a reader reports

A reader reports how many files it read, how many cases it ran, how many passed, how many it
skipped for each capability its port declares, each fault with its file, and, for each case that
failed, its id and what differed: the expected and the actual verdict, reason, index, constraint,
value or text, and the entry point that answered so. It passes only when no case failed and the
suite held no fault.
<!-- common: end -->

## The formats

A JSON Pointer here is text and tokens. No case holds a document, and no format evaluates a
pointer against one: section 4's evaluation and section 7's error handling are an application's.

| Format | Reads | Writes | RFC 6901 |
|---|---|---|---|
| `pointer` | a pointer's text, from text or from its UTF-8 octets | the text of tokens | section 3 |
| `fragment` | a URI fragment identifier, from text or from its ASCII octets | the fragment of tokens | section 6 |
| `array-index` | one reference token, decoded | nothing | section 4 |

Every accepted case of `pointer` and `fragment` holds `written`. Every case of `array-index` is
accepted: a token that is no array index is answered so, not refused.

### The value

The value of `pointer` and `fragment` is the pointer's reference tokens, in order: an array of
strings, each a token decoded, with no escape and no percent-encoding. `[]` is the empty pointer
and `[""]` the pointer of one empty token. `accepted` and `value` are such arrays, and a port's
value equals one where it holds the same tokens in the same order. No token holds a lone
surrogate: a port refuses to make such a pointer, and no case asks it to.

### The text

The text of `pointer` is section 3's: a sequence of code points, empty or each token after a `/`.
In a token `~0` is `~` and `~1` is `/`, read from the left, so `~01` is the token `~1` (section 4);
every other code point stands for itself, a control character, a space, `%`, `#` and every
character beyond ASCII among them.

- **What is no text is refused**: a lone surrogate, and octets that are not well-formed UTF-8 by
  the Unicode Standard's Table 3-7 (an octet that begins no sequence, an overlong form, an encoded
  surrogate, a code point past U+10FFFF, a sequence cut short). Section 3's `unescaped` range
  takes in the code points of the surrogates, and section 3 calls a pointer a Unicode string;
  refusing a lone surrogate is this README's choice, and the `choice-lone-surrogates` family holds
  its cases. Octets are UTF-8 by RFC 3629, which encodes no surrogate.
- **Writing** puts a `/` before each token, writes `~` as `~0` and `/` as `~1`, and every other
  character as itself. A pointer has exactly one text, so the text written is the text read.

### The fragment

The text of `fragment` is RFC 3986's `fragment` production (section 3.5), **without the `#`**
that separates it from the rest of a URI: what a URI parser hands back as the fragment. A `#` is
refused like any other character the production does not admit, so `#/foo` is refused at its
first character. That the input holds no `#` is this README's choice, and the
`choice-fragment-input` family holds its cases.

- **The characters** admitted are the letters and digits of ASCII, ``-._~!$&'()*+,;=:@/?``, and
  `%` followed by two hexadecimal digits of either case. Anything else is refused, a space, `#`,
  `[`, `"` and every character beyond ASCII among them: the fragment is a URI's, not an IRI's.
- **The octets** a fragment stands for, each admitted character its own octet and each `%XX` the
  octet it encodes, are the pointer's text in UTF-8, read as `pointer` reads octets. Any octet may
  be percent-encoded: `%2F` is a `/` and separates tokens, `%7E30` and `~%30` are the escape
  `~0`, and `%41` is `A` (section 6: the text is UTF-8 with what the production does not admit
  percent-encoded, so decoding every encoding is the way back).
- **Octets read as a fragment** are its characters, one an octet, so an octet beyond ASCII is a
  character the grammar refuses.
- **Writing** gives the text in UTF-8, each octet the production admits as itself and every other
  as `%` and two upper-case hexadecimal digits (RFC 3986 section 2.1; section 6's table): the
  spelling with the fewest encodings. So the fragment written may differ from the one read; the
  tokens it reads to are the same.

### The array index

The input of `array-index` is one reference token, decoded, as a value holds it: not a pointer's
text, so `~0` is the two characters `~` and `0`. `accepted` is an object of these members:

| Member | What it is | When |
|---|---|---|
| `array_index` | whether the token is section 4's `array-index`: `0`, or ASCII digits not led by `0`, of any length | always |
| `value` | its value, an integer from 0 to 2^53 - 1 (9007199254740991) | only where `array_index` is true and the value is at most 2^53 - 1 |
| `after_last` | whether the token is exactly `-`, section 4's element after the last | always |

Section 4 bounds no index. That an index beyond 2^53 - 1 has no value is this README's choice:
it is the greatest integer every port holds exactly, JavaScript's number included, and no array a
JSON document holds reaches it. The `choice-array-index-bound` family holds its cases. A port
answers no value in its own idiom; the Java port's `arrayIndex` answers -1.

## The layers, and the refusal given

A text is judged in layers, and the refusal given is the first in text order of the lowest layer
that refuses:

1. the fragment's grammar: `CHARACTER` and `PERCENT`, in the fragment form alone;
2. the encoding: `ENCODING`;
3. the pointer: `START`, then `ESCAPE`.

So a lone surrogate is the refusal of `/~x` followed by one, and a space is the refusal of a
fragment whose earlier octets are no UTF-8. `START` is always at the first character, and so is
always the pointer's first.

## The reasons

| Reason | Formats | What is wrong | `index` |
|---|---|---|---|
| `CHARACTER` | `fragment` | a character the fragment's grammar does not admit | that character |
| `PERCENT` | `fragment` | a `%` not followed by two hexadecimal digits, the end of the text included | the `%` |
| `ENCODING` | `pointer`, `fragment` | in a text, a lone surrogate; in octets, and in the octets a fragment stands for, a sequence that is not well-formed UTF-8 | the surrogate; the first octet of that sequence, which in a fragment is the character that writes it, the `%` where it is encoded |
| `START` | `pointer`, `fragment` | a pointer that is not empty and whose first character is not `/` | 0 |
| `ESCAPE` | `pointer`, `fragment` | a `~` not followed by `0` or `1`, the end of the text included | the `~`, which in a fragment is the character that writes it, the `%` of a `%7E` |

Every reason names an index. The sequence that is not well-formed begins at the first octet that
is not part of a well-formed sequence: an octet that begins none, or the first octet of a sequence
whose next octet is outside Table 3-7's range for its place, or that the text ends before. It is
where a strict decoder stops: Python's `UnicodeDecodeError.start`, Java's `CharsetDecoder` with
its malformed input reported.

An index counts code points of the text, or octets of `octets`. In a fragment every refusal falls
at or before its first character beyond ASCII, so its index is the same in every unit. In a
pointer's text an index after a character beyond ASCII is not: `/😀~` is refused at 2 in code
points, 3 in UTF-16 units and 5 in octets, and the cases hold such texts.

## The capabilities

| Capability | Cases | A port lacks it where |
|---|---:|---|
| `octets` | 174 | it reads no octets |
| `lone_surrogates` | 92 | its string cannot hold a lone surrogate |

## The families

| Family | Cases | What it aims at | Answers from |
|---|---:|---|---|
| [`array-index`](array-index.json) | 167 | Every ASCII character as a token, and tokens of digits, signs, points and spaces | RFC 6901 section 4 |
| [`beyond-ascii`](beyond-ascii.json) | 253 | Characters beyond ASCII and beyond the Basic Multilingual Plane in a pointer, raw and percent-encoded in a fragment, and as an array index | sections 3, 4 and 6; RFC 3986 section 3.5 |
| [`choice-array-index-bound`](choice-array-index-bound.json) | 16 | Array indexes at and beyond 2^53 - 1 | this README, The array index |
| [`choice-fragment-input`](choice-fragment-input.json) | 16 | Section 6's fragments with their `#`, and whole URIs, refused at the `#` or before | this README, The fragment |
| [`choice-lone-surrogates`](choice-lone-surrogates.json) | 44 | A lone surrogate in each place of a pointer's text, alone and with other faults | this README, The text |
| [`escapes`](escapes.json) | 156 | Every token of up to three of `~`, `0`, `1`, `/` and `a` | sections 3 and 4 |
| [`first-fault`](first-fault.json) | 176 | Texts, octets and fragments with two faults, in each order of the layers | this README, The layers |
| [`fragment-escapes`](fragment-escapes.json) | 156 | Every token of up to three of `~`, `%7E`, `0`, `%31` and `%2F` | section 6; RFC 3986 section 2.1 |
| [`fragment-grammar`](fragment-grammar.json) | 278 | Every ASCII character in a fragment's token and before its first separator, and `%` without two digits | RFC 3986 sections 2.1, 3.5 |
| [`fragment-spellings`](fragment-spellings.json) | 192 | Every ASCII character percent-encoded in each case, read as itself and written with the fewest encodings | section 6; RFC 3986 section 2.1 |
| [`grammar`](grammar.json) | 424 | The empty pointer, empty tokens, each escape, and every ASCII character in a token, first, and after a `~` | section 3 |
| [`module-tables`](module-tables.json) | 141 | The reads, refusals and writes the Java module's own tests state | as each case's |
| [`octets`](octets.json) | 121 | Octets that are no UTF-8, read as a pointer and as a fragment | section 3; RFC 3629; the Unicode Standard, Table 3-7 |
| [`percent-utf8`](percent-utf8.json) | 129 | A fragment's percent-encoded octets: each end of each UTF-8 length, and each kind of ill-formed sequence | section 6; RFC 3629 |
| [`rfc-examples`](rfc-examples.json) | 50 | Section 5's and section 6's tables, read and written, and section 4's `~01` | sections 4, 5 and 6 |
| [`sampled`](sampled.json) | 300 | Pointers and fragments of random tokens, and each with one character changed, removed or added | as each case's |
| [`writes`](writes.json) | 322 | Tokens written as a pointer and as a fragment: every ASCII character, escapes, empty tokens, characters beyond ASCII | sections 3 and 6; RFC 3986 section 2.1 |
| Total | 2,941 | | |

Every verdict, every value and every text written in the suite is computed twice: by
`../tools/write_cases.py`'s own scan, written from this README with its own UTF-8 decoder, and by
regular expressions written from the ABNF of RFC 6901 sections 3 and 4 and RFC 3986 section 3.5,
with Python's UTF-8 codec and `urllib.parse`'s `unquote_to_bytes` and `quote`, which share nothing
with it. The reason and the index are computed twice too: the second time from where the regular
expression stops matching and where the codec stops decoding. A case is written only where the two
agree. RFC 6901 names no reason and no index; they are this README's.

## Disputed cases

`../disputed/` holds the cases on which a port and this suite differ, out of the suite until the
owner rules. There are none, and the directory is absent: the Java module answers every case as
stated.

## The tools

They are in [`../tools/`](../tools/) and need Python 3.11 or later and nothing else.

```bash
python3 conformance/tools/write_cases.py        # writes the families and the disputed cases
python3 conformance/tools/write_cases.py --check
python3 conformance/tools/check.py              # the contract, the formats, this table, the writer
python3 conformance/tools/check.py --cases DIR  # another directory, without the writer
python3 conformance/tools/ltr8cases.py plant --kind answer --out DIR  # a copy with wrong answers
python3 conformance/tools/ltr8cases.py plant --kind layout --out DIR  # a copy with breaches
ruff check conformance/tools           # the lint, by tools/ruff.toml; it needs ruff
ruff format --check conformance/tools  # the layout, by the same
```

`ltr8cases.py` and `ruff.toml` are ltr8-io-standards' shared code, copied byte for byte; they are
changed there and synced. A new case goes at the end of its group in `write_cases.py`, so that no
id moves; a new family is a new file here, written by the tool, with its row in the table above.
