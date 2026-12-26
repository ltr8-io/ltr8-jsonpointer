# The conformance suite

This directory is the conformance suite of ltr8-jsonpointer: cases of texts, octets, tokens and
answers, in JSON, that every port must answer as stated. Each port has one test, its reader, that
reads every file here and checks every case against the library. This README is everything a
reader's author needs. Its first sections are the contract every ltr8 hub's suite shares, held byte
for byte with ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's formats,
values, reasons and families.

A port reads the suite at a hub commit it pins, or from a checkout the hub's checker has passed.

The cases are written to version 2 of the case format.

<!-- common: begin -->
## The version

This is version 2 of the case format. The version is raised when a reader written to the last one
would misread a case. The hub's README states the version its cases are written to on a line of
its own, before this contract, reading exactly `The cases are written to version N of the case
format.`, and the hub's checker holds that line to the version it checks. A reader states the
versions it reads. It finds that line first, and a suite with no such line, or of a version it
does not read, is refused as a fault whose message names the version found and the versions the
reader reads; no case of it is judged.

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
not asked to catch one: the hub's own checker does, and a port reads a pinned commit, or a checkout
the hub's checker has passed.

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
- `options`: absent, or an object of the options the question is asked under, each named and valued
  as this README's table of options says for the format. An option the object does not name is
  unset, and one this README gives a default then holds it. Which reads the question is asked of
  follows from the object (Judging a case). An option whose value is a list is the set the list
  holds, never a way of saying the option is unset. A list this README says admits what it holds
  admits nothing when it is empty, so no parser is made with it and the case refuses the options; a
  list that excludes what it holds excludes nothing when it is empty, and the parser is made as the
  options are written.
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it. A case that holds
    one holds no `options`, since a write is asked of no parser, unless this README says that the
    format's writer takes them.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly when this README says the format writes;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, one of the format's reasons in this README, and `index`, an integer of
    zero or more. With `input` or `octets`, the port refuses the text with its syntax refusal, of
    that reason, at that index, and `index` is absent exactly where this README says the reason
    names no position. With `value`, the port's writer refuses the value, and `index` is absent: a
    value has no position. The reason is the case's name for why the value is refused, and a
    port's writer refusal need not carry it as data (Judging a case).
  - beside a `reason` and its `index`, possibly `value`, a text value. A case holds it only where
    this README says that a refusal of the format carries a value, and the value holds nothing made
    of the input, since a refusal holds nothing of it (Judging a case). The index is into the
    caller's own text.
  - `constraint`, a string, the name of the option broken, as `options` names it, which the case
    sets or which has a default; or of a rule this README lists for the format: one its parser
    holds every value to, which no option sets. The port refuses with its constraint refusal,
    naming that option or rule, and no index. What breaks it is the value read, from a text of the
    format, unless this README says that the constraint is on the text: then the text is refused
    for it whether or not it is of the format. A port names a constraint as it names the option or
    the rule, in its own casing: `allow_idn` is `ALLOW_IDN` or `allowIdn`, and nothing else.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that answers
  only whether a text is of it reads no value: its `accepted` is `true` where the text is of it
  and `false` where it is not, and its `refused` is only ever the options.
- `written`: a text value, the text the format writes for the value: the value read, for a case
  with `input` or `octets`, or `value`.

## Text values

A text value is a sequence of Unicode code points. Every string in a case is one: an `input`, a
`written`, and any string within a `value`, an `accepted` or an option. Each is written in one of
two ways:

- a JSON string, whose escapes the reader's JSON parser decodes. A string never holds a lone
  surrogate, escaped or not; a surrogate pair's escapes denote the one supplementary code point
  they encode.
- exactly when the text holds a lone surrogate (a code point from U+D800 to U+DFFF), a JSON array
  of its code points, each an integer from 0 to 1114111 (0x10FFFF). An array never holds a high
  surrogate directly followed by a low one.

"Exactly when" holds both ways: an array that holds no lone surrogate, the empty array among them,
is a fault where a text is, and so is a string that holds a lone surrogate. No shape a hub gives a
value holds an array of integers one of which is from 55296 to 57343 (U+D800 to U+DFFF) but as a
text, so a reader tells a text written as an array by its content. A port whose string type
cannot hold a lone surrogate declares that it lacks the capability `lone_surrogates` (below).

A text that holds a lone surrogate has no octets: no UTF-8 encodes it, and it is never read as
octets. An encoder that writes another character in its place, as JavaScript's `TextEncoder` writes
U+FFFD and Java's `String.getBytes` a question mark, gives the octets of another text, so a reader
that reads a case's `input` as its UTF-8 octets asks no such read of such an input.

## Indexes and lengths

An index counts the code points of the text read from its start, the first being 0, a
supplementary character counting as one; the end of the text is its length. Where the input is
`octets`, or a port reads a case's `input` as its UTF-8 octets, the index counts octets instead:
the octet index of the code-point index `i` is the length of the UTF-8 encoding of the text's
first `i` code points. A port whose own index counts another unit, UTF-16 units in Java and
JavaScript or octets in Go and Rust, converts it before comparing. The conversion is exact: an
index stands before a character or at the end, never inside one. A port's index that falls
outside the text, or inside a character, fails the case: the reader never reads it as no index.
A refusal's index is into the text read, the caller's own, whether or not the refusal holds a
`value`.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states of the value counts the value's own unit, which this README names for the
option.

A length an option states of the text counts its code points too, in every port. A lone surrogate
counts one, and so does a surrogate pair. Where the input is `octets`, each well-formed character of
their UTF-8 counts one, and so does each maximal subpart of an ill-formed sequence (the Unicode
Standard, section 3.9), the one U+FFFD a decoder puts in its place: `E2 82` is one, and `ED A0 80`,
the octets of an encoded surrogate, three.

## Judging a case

A case with no `options` is asked of every read the port has for the format: its plain reads and a
parser made with no option. A case with `options` is asked of the parser made with them alone.
The questions a port may answer for a format are these, and the hub's `docs/surface.md` gives each
port's name for each:

- a read that raises a refusal;
- a read that answers nothing where it refuses, an absent value;
- a read that answers whether the text is of the format;
- a read of octets;
- a read of a range of a larger text, where both a refusal's index and an accepted read's end
  count from the larger text's start;
- the making of a parser from options;
- the judgement of a value by the options, which answers the option or rule it breaks, or none;
- why and where a text is refused, answered without raising;
- a write.

In a language that raises nothing, as Go and Rust, the read that raises a refusal is the one that
returns it as an error. What this contract says of a refusal raised holds of one returned.

A reader asks a case through every one of these its port has. A port that lacks a read of a range
or a refusal answered without raising skips no case for it, and declares nothing; a port that
cannot answer a case at all declares a capability (below). The reader holds each answer to the
case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states
  none. Where this README says that a refusal of the format carries a value, it has the case's, or
  none where the case states none. The refusal answered without raising gives the same. Every other
  read refuses. A port that gives the format no raising read, only a boolean or an absent value, is
  held to the verdict alone.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming the
  case's option or rule, and the refusal answered without raising names the same. Every other read
  refuses. The judgement of the value names the same too. To have the value, the reader reads the
  text again with the case's options, leaving out each that names a constraint on the value. One
  that names a constraint on the text stays, and so does one that says how a text is read. The
  reader then asks the judgement of that value by all the case's options. It asks none where the
  constraint is on the text, since no value is judged, nor where no read of the port gives the
  value, as where each holds the rule that is broken.
- **Refused, the options.** Making the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every read accepts, and the value read equals `accepted` as this README says for
  the format; the judgement of it by the case's options names nothing. Where the case holds
  `written`, the port's writer for the format, given the value read, writes exactly that text. A
  format that answers whether answers `true` or `false` through every read, as `accepted` states.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it:
  the text is exactly `written`, or the writer refuses. A writer's refusal is held to the verdict
  alone: it is the port's own error, which need not carry the reason as data, and the reader fails
  the case only where the value is written.

What a read's refusal carries, by this contract, is its reason and its index, or its constraint, and
the value of a format whose refusals carry one. A refusal holds nothing of the input, in every port,
and is safe to log. Its message states the reason, the index, counted in the caller's own text, and
a length or a count. No message, field or cause holds a character or an octet of the input, quoted
or otherwise: no field returns the text, and no refusal keeps a host's error as its cause. An
argument the caller gave, a limit, an index or a code point, is outside the rule. A caller that
shows its text quotes it itself, with ltr8-unicode-units' quotation. The words of a message are each
port's own, and no case states them. Raising anything else, a refusal
of another type or reason, or any abnormal end, fails the case. A case passes when all of this
holds. Where this README allows a port another answer, a rule that names the port's entry in the
hub's `docs/differences.md` and allows that and nothing wider, a reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask that a port may be unable to ask. A case's content marks
each capability it asks, and there are four kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case holding a text written as an array of code points, anywhere.
- a writer's reason, named as the reason is: a `value` case refused for that reason. A port whose
  value cannot hold what the writer refuses for that reason lacks it.
- a capability of the hub's own, which its README states in one sentence: what in a case's content
  marks it, and what a port lacks that cannot ask it.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other. A declaration that marks no case of the suite
fails the reader, and so does a skip that no declaration marks. No other case is skipped.

## A limit

A limit is a refusal that no option moves (`docs/limits.md` of ltr8-io-standards): its receiver
must store the value another way, or use another reader. The case format has no kind of refusal for
it.

- The hub's README lists its limits under `## The limits`, outside this contract. A table of
  `Refusal`, `Reads`, `What it holds` and `Bound` has a row for each: the reason or constraint in
  backquotes, and the formats it applies to. A hub with no limit says `No refusal of this library
  is a limit.` in its place. A second table, of `` `max_length` of ``, `Default` and `Ceiling`,
  gives the ceiling of each format that holds a `max_length`, eight times its default.
- A case refused for a limit states its refusal as any other: a `reason`, or a `constraint`.
- A reader maps the list onto its port's kind of refusal, and the cases need no other key.
- The hub's checker holds the list to the suite: each reason or constraint is one of each format
  the row reads, and a case of each format is refused with it; each ceiling is eight times its
  default; and each format with a `max_length` has a row.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Where such a choice is met within a family of the standard's
answers, this README lists it instead, under the heading `## The choices`, in a table of one row a
choice whose last cell names, each in backquotes, the ids of the cases that rest on it; the hub's
checker holds each id to the suite. Every other answer is the standard's.

A case on which a port and the standard, or the suite's own derivation, disagree is not in the
suite. It is in `../disputed/`, laid out as a family's file, each case holding after its other keys
a `dispute`: a string saying what each side answers and the clause of the standard. No reader reads
that directory; it waits for the owner's ruling, and then moves into the suite or out of the hub.

## When the suite and a reader disagree

A reader fails, as a fault of the suite and not as a case, on anything this README does not
describe:

- in the README: no line stating the version, or a version the reader does not read;
- in the directory: an entry whose name ends in `.json` that is not a regular file; no file; no
  case in any file;
- in a file: a byte that is neither printable ASCII nor a line feed, or a byte order mark; a breach
  of strict JSON, where the reader's parser can tell; `null`; a `family` that is not the file's
  name;
- a key this README does not name, in a file, a case or a refusal; a key it requires that is
  missing; a case holding two of `input`, `octets` and `value`, or two of `refused`, `accepted` and
  `written` where one is allowed;
- a value of the wrong kind: a number that is no integer, a string holding a lone surrogate, an
  array of code points holding none where a text is, an `octets` that is no lower-case base16;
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

Every accepted case of `pointer` and `fragment` holds `written`. `array-index` answers questions
of a token and reads no text: its input is a token as a value holds it, and every case of it is
accepted, a token that is no array index answered so, not refused.

### The value

The value of `pointer` and `fragment` is the pointer's reference tokens, in order: an array of
strings, each a token decoded, with no escape and no percent-encoding. `[]` is the empty pointer
and `[""]` the pointer of one empty token. `accepted` and `value` are such arrays, and a port's
value equals one where it holds the same tokens in the same order. No token of a pointer holds a
lone surrogate, so no `accepted` holds one. A `value` whose token holds one, that token written
as its code points (`["a", [55296]]` is two tokens), is refused for `ENCODING` with no index and
no `written`: a port refuses to make such a pointer, and so has none to write.

A port whose token is octets, as Go's `string` is, holds no lone surrogate and can be given a token
that is no UTF-8. It refuses to make that pointer, for `ENCODING` and with no index, and never
writes another character in the octets' place. No case states one, since a case's token is a text,
and the port tests it for itself. In a language whose token is UTF-8 always, as Rust's `str` is, the
making of a pointer refuses nothing.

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
  Where a port's value is the pointer's text, the writer given the value read is that text
  written again from its tokens.

### The fragment

The text of `fragment` is RFC 3986's `fragment` production (section 3.5), **without the `#`**
that separates it from the rest of a URI: what a URI parser hands back as the fragment. A `#` is
refused like any other character the production does not admit, so `#/foo` is refused at its
first character. That the input holds no `#` is this README's choice, and the
`choice-fragment-input` family holds its cases. It is not the WHATWG URL Standard's `hash`, which
keeps the `#` and leaves `^`, `|`, `\`, `[`, `]`, `{` and `}` as written; this format refuses each
of those as `CHARACTER`, so a fragment taken from that parser is read with its `#` removed and may
still be refused.

- **The characters** admitted are the letters and digits of ASCII, ``-._~!$&'()*+,;=:@/?``, and
  `%` followed by two hexadecimal digits of either case. Anything else is refused, a space, `#`,
  `[`, `"` and every character beyond ASCII among them: the fragment is a URI's, not an IRI's.
- **The octets** a fragment stands for, each admitted character its own octet and each `%XX` the
  octet it encodes, are the pointer's text in UTF-8, read as `pointer` reads octets. Any octet may
  be percent-encoded: `%2F` is a `/` and separates tokens, `%41` is `A`, and `%7E0`, `~%30` and
  `%7E%30` are each the escape `~0` (section 6: the text is UTF-8 with what the production does not
  admit percent-encoded, so decoding every encoding is the way back).
- **Octets read as a fragment** are its characters, one an octet, so an octet beyond ASCII is a
  character the grammar refuses. A reader that reads a fragment case's `input` as octets reads its
  UTF-8: every refusal of a fragment falls at or before its first character beyond ASCII, and no
  accepted fragment holds one, so the index is the same in code points and in octets.
- **Writing** gives the text in UTF-8, each octet the production admits as itself and every other
  as `%` and two upper-case hexadecimal digits (RFC 3986 section 2.1; section 6's table): the
  spelling with the fewest encodings. So the fragment written may differ from the one read; the
  tokens it reads to are the same.

### The length of a text

`pointer` and `fragment` each hold the length of the text they read to two options, before any
character is read. A case states them in its `options`, and each is an integer.

| Option | Admits | Where a case does not set it |
|---|---|---|
| `min_length` | a text of at least this length, 0 or more | any length |
| `max_length`, of a `pointer` | a text of at most this length, 0 to 8,192 | 1,024 |
| `max_length`, of a `fragment` | a text of at most this length, 0 to 65,536 | 8,192 |

The length is the text's code points (Indexes and lengths), as the text is written: `~0` counts
two, and in a fragment `%C3%A9` counts six. So 1,023 characters of any width after a `/` are a
pointer of 1,024 and are read by default, and 1,024 are refused. A read of a range holds the range's
length.

A text of a length they refuse is refused for that, whatever else is wrong with it, naming the
option and no index. The refusal is a constraint on the text, so no value is judged by it.

The empty text is a pointer, so a `max_length` of 0 admits it and nothing more. A parser is not
made, and the case is `{"options": true}`, where either option is negative, where `max_length` is
above its upper bound, or where `min_length` is above `max_length`, set or by default.

A 0 is a number that a caller sets, and no option left out. A language whose options are fields with
a zero value tells the two apart, as with a pointer in Go. A port whose type for an option cannot
hold a number that a case states cannot be given it, and that is its refusal. Four cases state one
below 0, `choice-length-limit.pointer.refused.1` and `.2` and
`choice-length-limit.fragment.refused.1` and `.2`, which an unsigned integer cannot hold. Its reader
passes those, as cases run and not skipped, and asserts their number.

The defaults and the upper bounds are the library's own: RFC 6901 bounds no pointer, and RFC 3986 no
fragment.

A limit is on a text that is read. Making a pointer from its tokens is not limited, nor is writing
one, so a port may write a text longer than its read admits. `array-index` is asked of a token a
caller holds, and has no option.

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
answers no value in its own idiom, as [`../../docs/differences.md`](../../docs/differences.md)
lists.

## The questions every accepted case asks

A pointer has exactly one text, so its text and its tokens each give the other, and a port may hold
either as its value. A fragment has many spellings of one pointer, so a `fragment` case states the
tokens it reads to, and its `written` is one spelling among them. Beside the reads, a reader asks
the port these of every accepted case of `pointer` and `fragment`:

- the writer given the pointer read writes exactly `written`, and `written` read again by the
  case's format, under its `max_length` and no `min_length`, is the same pointer;
- the pointer made from the `accepted` tokens, asked for its tokens, answers them;
- where there is a token, the text of the pointer's parent is the text of all its tokens but the
  last, and the parent's child with the last token is the pointer;
- the pointer of no tokens has the empty text;
- of a `fragment` case, the pointer read equals the pointer made from its `accepted` tokens.

## The layers, and the refusal given

A text whose length the options refuse is refused for that. Any other is judged in layers, and the
refusal given is the first in text order of the lowest layer that refuses:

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
| `ENCODING` | `pointer`, `fragment` | in a text, a lone surrogate; in octets, and in the octets a fragment stands for, a sequence that is not well-formed UTF-8; in a token to write, a lone surrogate | the surrogate; the first octet of that sequence, which in a fragment is the character that writes it, the `%` where it is encoded; none for a token to write |
| `START` | `pointer`, `fragment` | a pointer that is not empty and whose first character is not `/` | 0 |
| `ESCAPE` | `pointer`, `fragment` | a `~` not followed by `0` or `1`, the end of the text included | the `~`, which in a fragment is the character that writes it, the `%` of a `%7E` |

Every reason names an index where a text is read. The sequence that is not well-formed begins at the
first octet that is not part of a well-formed sequence: an octet that begins none, or the first
octet of a sequence whose next octet is outside Table 3-7's range for its place, or that the text
ends before. It is where a strict decoder stops: Python's `UnicodeDecodeError.start`, Java's
`CharsetDecoder` with its malformed input reported. The rule is whole in these words, and a port
needs no decoder of its host's to follow it; those two are named only as agreeing with it.

An index counts code points of the text, or octets of `octets`. In a fragment every refusal falls
at or before its first character beyond ASCII, so its index is the same in every unit. In a
pointer's text an index after a character beyond ASCII is not: `/😀~` is refused at 2 in code
points, 3 in UTF-16 units and 5 in octets, and the cases hold such texts.

## The capabilities

| Capability | Cases | A port lacks it where |
|---|---:|---|
| `octets` | 522 | it reads no octets |
| `lone_surrogates` | 122 | its string cannot hold a lone surrogate, or is octets |
| `ENCODING` | 16 | its token cannot hold a lone surrogate, so it has no value to refuse |

## The limits

A limit is a refusal that no option moves, by the owner's rule of 2026-12-16
(ltr8-io-standards `docs/limits.md`): its receiver must store the value another way, or use
another reader. A case refused for a limit states its refusal as any other, and a reader maps
this list onto its port's kind of refusal.

No refusal of this library is a limit.

`max_length` is a constraint, which a caller raises up to its ceiling. A text over a
`max_length` at its ceiling can be moved no further.

| `max_length` of | Default | Ceiling |
|---|---:|---:|
| `pointer` | 1,024 | 8,192 |
| `fragment` | 8,192 | 65,536 |

## The choices

Each of these is a choice this README makes, met by cases in families of the standard's answers;
the `choice-` family of each holds the rest.

| Choice | Made by | Cases |
|---|---|---|
| A lone surrogate in a pointer's text is refused | this README, The text | `first-fault.text.3`, `first-fault.text.4`, `first-fault.text.8`, `first-fault.text.9`, `first-fault.text.13`, `first-fault.text.14`, `first-fault.text.15`, `first-fault.text.16`, `first-fault.text.17`, `first-fault.text.18`, `first-fault.text.19`, `first-fault.text.20`, `first-fault.text.21`, `first-fault.text.22`, `first-fault.text.23`, `first-fault.text.24`, `first-fault.text.27`, `first-fault.text.28`, `first-fault.text.32`, `first-fault.text.33`, `first-fault.text.37`, `first-fault.text.38`, `first-fault.text.39`, `first-fault.text.40`, `first-fault.text.41`, `first-fault.text.42`, `first-fault.text.43`, `first-fault.text.44`, `first-fault.text.45`, `first-fault.text.46`, `first-fault.text.47`, `first-fault.text.48`, `module-tables.text-surrogate.1`, `module-tables.text-surrogate.2`, `module-tables.text-surrogate.3`, `module-tables.text-surrogate.4`, `module-tables.text-surrogate.5`, `module-tables.text-surrogate.6`, `module-tables.text-surrogate.7`, `module-tables.text-surrogate.8` |
| A fragment is read without its `#` | this README, The fragment | `fragment-grammar.first.36`, `module-tables.fragment.2`, `module-tables.fragment.3` |
| An array index beyond 2^53 - 1 has no value | this README, The array index | `module-tables.index.6`, `module-tables.index.24`, `module-tables.index.25`, `module-tables.index.26` |

## The families

| Family | Cases | What it aims at | Answers from |
|---|---:|---|---|
| [`array-index`](array-index.json) | 167 | Every ASCII character as a token, and tokens of digits, signs, points and spaces | RFC 6901 section 4 |
| [`beyond-ascii`](beyond-ascii.json) | 508 | Characters beyond ASCII and beyond the Basic Multilingual Plane in a pointer, raw and percent-encoded in a fragment, and as an array index; the first and the last character that each leading octet of UTF-8 begins | sections 3, 4 and 6; RFC 3986 section 3.5 |
| [`choice-array-index-bound`](choice-array-index-bound.json) | 16 | Array indexes at and beyond 2^53 - 1 | this README, The array index |
| [`choice-fragment-input`](choice-fragment-input.json) | 16 | Section 6's fragments with their `#`, and whole URIs, refused at the `#` or before | this README, The fragment |
| [`choice-length-limit`](choice-length-limit.json) | 185 | Texts at the length limit and past it in code points, by default, set lower, set higher and to its upper bound, and below and at a least length, in ASCII and beyond it, well formed and not, a lone surrogate one, and octets that are no UTF-8, a maximal subpart one; options that admit nothing; a text written past the limit | this README, The length of a text |
| [`choice-lone-surrogates`](choice-lone-surrogates.json) | 60 | A lone surrogate in each place of a pointer's text, alone and with other faults, and in a token to write | this README, The text and The value |
| [`escapes`](escapes.json) | 156 | Every token of up to three of `~`, `0`, `1`, `/` and `a` | sections 3 and 4 |
| [`first-fault`](first-fault.json) | 176 | Texts, octets and fragments with two faults, in each order of the layers | this README, The layers |
| [`fragment-escapes`](fragment-escapes.json) | 156 | Every token of up to three of `~`, `%7E`, `0`, `%31` and `%2F` | section 6; RFC 3986 section 2.1 |
| [`fragment-grammar`](fragment-grammar.json) | 282 | Every ASCII character in a fragment's token and before its first separator, and `%` without two digits | RFC 3986 sections 2.1, 3.5 |
| [`fragment-spellings`](fragment-spellings.json) | 192 | Every ASCII character percent-encoded in each case, read as itself and written with the fewest encodings | section 6; RFC 3986 section 2.1 |
| [`grammar`](grammar.json) | 424 | The empty pointer, empty tokens, each escape, and every ASCII character in a token, first, and after a `~` | section 3 |
| [`host-patterns`](host-patterns.json) | 48 | Texts that a host's pattern or its reader of an integer takes and the grammars do not: a line's end after a token, digits of other scripts after ASCII's, and a line's end within a pointer, which is a character as any other | sections 3, 4 and 6; RFC 3986 sections 2.1, 3.5 |
| [`module-tables`](module-tables.json) | 141 | Reads, refusals and writes first stated as one port's test tables; no port is the reference | as each case's |
| [`octets`](octets.json) | 421 | Octets that are no UTF-8, read as a pointer and as a fragment: alone, after whole characters of two octets, three and four, before each octet of a text and at its end, a character cut where the text ends, long texts, and each leading octet before the octets just outside those that may follow it | section 3; RFC 3629; the Unicode Standard, Table 3-7 |
| [`percent-utf8`](percent-utf8.json) | 283 | A fragment's percent-encoded octets: each end of each UTF-8 length, each kind of ill-formed sequence, and each leading octet before the octets just outside those that may follow it | section 6; RFC 3629 |
| [`rfc-examples`](rfc-examples.json) | 50 | Section 5's and section 6's tables, read and written, and section 4's `~01` | sections 4, 5 and 6 |
| [`sampled`](sampled.json) | 300 | Pointers and fragments of random tokens, and each with one character changed, removed or added | as each case's |
| [`writes`](writes.json) | 322 | Tokens written as a pointer and as a fragment: every ASCII character, escapes, empty tokens, characters beyond ASCII | sections 3 and 6; RFC 3986 section 2.1 |
| Total | 3,903 | | |

Every verdict, every value and every text written in the suite is computed twice: by
`../tools/write_cases.py`'s own scan, written from this README with its own UTF-8 decoder, and by
regular expressions written from the ABNF of RFC 6901 sections 3 and 4 and RFC 3986 section 3.5,
with Python's UTF-8 codec and `urllib.parse`'s `unquote_to_bytes` and `quote`, which share nothing
with it. The reason and the index are computed twice too: the second time from where the regular
expression stops matching and where the codec stops decoding. A case is written only where the two
agree. RFC 6901 names no reason and no index; they are this README's.

## Disputed cases

`../disputed/` holds the cases on which a port and this suite differ, out of the suite until the
owner rules. There are none, and the directory is absent: no port disputes a case.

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
