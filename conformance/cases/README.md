# The conformance suite

This directory is the conformance suite of ltr8-jsonpointer: cases of texts, octets, tokens and
answers, in JSON, that every port must answer as stated. Each port has one test, its reader, that
reads every file here and checks every case against the library. This README is everything a
reader's author needs. Its first sections are the contract every ltr8 hub's suite shares, held byte
for byte with ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's formats,
values, reasons and families.

A port reads the suite at a hub commit it pins, or from a checkout the hub's checker has passed.

The cases are written to version 3 of the case format.

<!-- common: begin -->
## The version

This is version 3 of the case format. The version is raised when a reader written to the last one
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
  as this README's table of options says for the format, for its read and its write alike. An
  option the object does not name is unset, and one this README gives a default then holds it.
  Which reads and writes the question is asked of follows from the object (Judging a case). An
  option whose value is a list is the set the list holds, never a way of saying the option is unset.
  A list this README says admits what it holds admits nothing when it is empty, so no parser is made
  with it and the case refuses the options; a list that excludes what it holds excludes nothing when
  it is empty, and the parser is made as the options are written.
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it under the case's
    `options`, or under none where it holds none.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly where this README says, of the format, that an accepted read holds it. A
    format may write values, through `value` cases, while its reads hold none, as where two hosts'
    types write two texts for one value read: one that reduces a rational and one that keeps its
    terms as read;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, and `index`, an integer of zero or more. With `input` or `octets`, the
    reason is one of the format's reasons of a read in this README, and the port refuses the text
    with its syntax refusal, of that reason, at that index, and `index` is absent exactly where
    this README says the reason names no position. With `value`, the reason is a reason of a read
    of the format or one of its writer's reasons (Judging a case, A writer's reason), the port's
    write refuses the value for it, and `index` is absent: a value has no position, and the case
    states no text the write would have made. Where the reason is a read's, the port's refusal
    still carries its index into that text (Indexes and lengths), which the reader does not
    compare.
  - `constraint`, a string, the name of the option broken, as `options` names it, which the case
    sets or which has a default; or of a rule this README lists for the format: one its parser holds
    every value to, which no option sets. The port refuses with its constraint refusal, naming that
    option or rule, and no index. What breaks it is the value read, from a text of the format,
    unless this README says that the constraint is on the text, or that it is judged of the text
    before its form, as a length in the value's unit counted from the text's size: then the text is
    refused for it whether or not it is of the format, and a text not of the format gives no value.
    With `value`, the port's write refuses the value for it: the value breaks it, or the text the
    write would write breaks a length. A port names a constraint as it names the option or the rule,
    in its own casing: `max_length` is `MAX_LENGTH` or `maxLength`, and nothing else.
  - beside a `constraint` that bounds a length, `min_length`, `max_length` or `length`, and
    beside no other, `count`: an integer of zero or more, the count the bound was held to
    (Indexes and lengths). A read's refusal for a length of two units that the text is within
    holds none.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that answers
  only whether a text is of it reads no value: its `accepted` is `true` where the text is of it
  and `false` where it is not, and its `refused` is only ever the options.
- `written`: a text value, the text the format writes for the value under the case's options: the
  value read, for a case with `input` or `octets`, or `value`.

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
outside the text, or inside a character, fails the case; the reader takes for no index only the
port's sign of none, below.

A refusal's index has one rule, in every port. It counts from the start of the text, and not from
the start of a range of it that is read or written: of a read and of a write of a text, the text is
the caller's own. A refusal whose reason names no place carries no index: a port gives -1 where its
index is an integer that cannot be absent, as in Java and Go, and an absent index otherwise, as
`undefined` and `None`. A caller passes it through unchanged and reads no character by it. A write
of a text is refused as the read of that text, with the read's index. A write of a value refused for
a reason a read gives is refused as the read of the text the write would have made: the same reason,
and the same index, into that text. A case states no index for a writer's reason; a port's refusal
for one carries an index only where the hub's README says what it names, into the value the write
was given and counted as every index is, and no index otherwise. The index a caller's refusal is
handed counts from the start of the text it is handed with: where a write of a range hands it the
range's text, the index is into that text, and the library's own refusal, which carries the caller's
whole text, counts from that text's start. A case states the index of a read and of a write of a
text; it states none of a write of a value, since it states no text the write would have made, and
the reader compares none there, so that a port's own tests hold it.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states of the value counts the value's own unit, which this README names for the
option.

A length an option states of the text counts its code points too, in every port. A lone surrogate
counts one, and so does a surrogate pair. Where the input is `octets`, each well-formed character of
their UTF-8 counts one, and so does each maximal subpart of an ill-formed sequence (the Unicode
Standard, section 3.9), the one U+FFFD a decoder puts in its place: `E2 82` is one, and `ED A0 80`,
the octets of an encoded surrogate, three.

A refusal for a length holds its `count` in the unit of the length it bounds, but as the next
paragraph says of a length of two units. Of a read, it is the code points of the text read, counted
as above, or the value's own unit where this README says the option counts the value. Of a write, it
is the same count of the text the write would have written, or of the value where the option counts
the value. The bound the count was held to is no key of a case (Judging a case, A refusal's
figures).

A length this README says counts the text in one read and the value in another, as a `max_length`
that holds a text's code points and, of a read that makes a value of more digits than its text, the
value's digits written out, is a length of two units. A refusal for one holds its `count` where the
text itself breaks the bound: the text's code points. Where the text is within the bound and the
value written out broke it, the refusal holds no `count`: the case states none, a port's refusal
carries none, which is the absent figure of its language, and a reader holds that it is absent. A
write of a text refuses as the read does. A write's refusal of a value for such a length always
holds one: the code points of the text it would have written. For an accepted text, a text written
and a write, a length of two units is a length on the text. A read whose text breaks the bound is
refused for a constraint on the text, and is not read again. A read whose text is within the bound
is refused for a constraint on the value, which broke it: it is read again and written again
(Judging a case, Refused, with a constraint), the length left out holding its default, or the figure
this README gives the read again, and not its ceiling, and the write's refusal is taken by its
constraint and a count that breaks the case's bound, since the case states none.

## Judging a case

A case with no `options` is asked of every read and every write the port has for the format: its
plain ones, and those of a parser made with no option. A case with `options` is asked of the
parser made with them alone. A parser is what a port makes from options to read the format, and to
write it where the format writes; in a port that has formats, it is the format made from them. The
questions a port may answer for a format are these, and the hub's `docs/surface.md` gives each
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
- a write of a value, of each host type the port writes for the format, into a text and, where the
  port writes octets, into octets;
- a write by parts;
- a write of a text, which writes the text as given;
- the check of a write, which answers whether a value, its parts or a text would be written.

In a language that raises nothing, as Go and Rust, the read that raises a refusal is the one that
returns it as an error. What this contract says of a refusal raised holds of one returned.

A reader asks a case through every one of these its port has. A port that lacks a question
declares nothing for it and skips no case: it may have no read of a range, no refusal answered
without raising, no write by parts, no write of a text, or no check of a write. A port that has
the question but cannot ask a case of it declares a capability (below): one whose write takes no
options declares `write_options`, and skips each `value` that holds an option this README's list
of the writer's options does not. The reader holds each answer to the case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states none.
  The refusal answered without raising gives the same. Every other read refuses. A port that gives
  the format no raising read, only a boolean or an absent value, is held to the verdict alone.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming the
  case's option or rule and carrying the case's `count` where it holds one, and no count where the
  case holds none, of a length of two units, and the refusal answered without raising gives the
  same. Every other read refuses. The judgement of the value names the same too. To have the value,
  the reader reads the text again with the case's options, leaving out each that names a constraint
  on the value. One that names a constraint on the text stays, and so does one that says how a text
  is read. The reader then asks the judgement of that value by all the case's options, and writes
  that value through every write of the parser made with them all, and of no other: no bound is
  lifted for the write again, as a spelling out of bounds lifts one, and nothing it refuses is read
  back. Each write refuses as the rule of
  a write (below) says, in the read's order: the reader takes the case's constraint, with the case's
  `count` where it holds one, and of a length of two units the case holds no count for, with a count
  that breaks the case's bound, or a refusal for a length that the case sets, which the text the
  write would write breaks, and nothing else. For such a length it compares no `count`, since the
  case states no text written. A hub writes no case refused for a constraint on the value read whose
  value, written again under all the case's options, has a text that breaks a length held by its
  default, which the case does not set. Where a format has such a value, the hub states that write
  as a `value` case of its own, refused for that length with its `count`. The hub's checker cannot
  see such a case, since a refused read states no value: the hub's generator holds it. A length this
  README says counts the value is a constraint on the value as any other: its value is read again
  and written again, and the write's `count`, of the same value, is the case's. The reader asks
  neither where the constraint is on the text, as a length that counts the text is, since no value
  is judged and a write chooses its own spelling, nor where no read of the port gives the value, as
  where each holds the rule that is broken, or where the text, read without the constraint, is
  refused. Where a constraint left out is itself a length, its default holds in the read again, as
  for any option the case does not set, and not its ceiling; where this README says the read again
  sets it to a figure of its own, as the format's greatest length, the reader reads again so.
- **Refused, the options.** Making the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every read accepts, and the value read equals `accepted` as this README says for the
  format; the judgement of it by the case's options names nothing. Where the case holds `written`,
  every write of the parser the case is asked of, given the value read, writes exactly that text,
  but where the case is a spelling out of bounds (below). Wherever a reader asks a parser to write
  `written`, here and in a spelling out of bounds, it asks that same parser to read `written`, and
  holds the value it reads to the value the case's read gave, as the rule of a write says: the same
  value. The equality is of the values, as this README states them. Where `accepted` states a form
  and not only a value, as of a part not written or a magnitude as written, the read back is held to
  what this README says a read back of the form gives, and not to the form: a hub whose `accepted`
  is a form states that in its README. A `value` case is no part of this: its write may round. A
  format that answers whether answers `true` or `false` through every read, as `accepted` states.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it
  through every write of the parser the case is asked of: each writes exactly `written`, or each
  refuses as `refused` states. A refusal with a reason gives that reason; one with a constraint
  names it, with the case's `count` where it holds one. A write's refusal for a reason of a read
  names the index that read gives, into the text the write would have written (Indexes and
  lengths); a case names none, and the reader compares none.

**The rule of a write.** A write of a value appends a text that the same parser reads back as the
same value. It judges the value as that read would judge the text it would write, in the read's
order, a length first, once no writer's reason refuses it: it refuses where that read would refuse
the text, with the refusal the read would give, and it refuses a value the format cannot spell, for
a writer's reason (below). A writer's reason is judged first, before the lengths and every option: a
value the form cannot spell has no text to judge, and a value past the library's range is refused
for it whatever its text's length. So where a value read is refused for a `max`, and the text its
write would write is shorter than the case's `min_length`, the write is refused for `min_length`. A
write past a bound on a run of digits is refused for the reason `## The bounds of a run of digits`
gives, with the read's kind (The kind of a write's refusal), and no index is compared. Its one
exception is a spelling out of bounds. The cases state the rule, and the reader holds it by them and
by the questions below.

**The kind of a write's refusal.** A writer's reason, a row of `## The writer's reasons`, is given
with the port's refusal for a value it cannot write, whose name the hub's `docs/surface.md` gives,
whether a read has a reason of that name or not. A reason of a read that is no row of that table is
given with the port's syntax refusal, of that reason, or with its limit refusal where this README
lists the reason as a limit (A limit). A constraint is given with the port's constraint refusal,
naming it, or with its limit refusal where this README lists it as a limit. No index of a write's
refusal is compared. A write that refuses with another kind than this, or with another reason or
constraint, fails the case, and so does one that refuses where the case states `written`, or writes
where it states a refusal. A port that declares `write_reasons` is held to the verdict alone.

**A spelling out of bounds.** A case may hold a bound that judges a text's spelling, a length, a run
of digits or a text's exact value, by setting it or, but for a text's exact value, by its default,
which the text read keeps and `written` breaks: a duration read from `P1D` under a `max_length` of 3
is written `PT24H`. Then the write of the value read is refused for that bound. For a length, it is
refused with the constraint the bound is named for, and the code points of `written` as its `count`.
For a run of digits, it is refused with the reason this README gives the bound, and no index is
compared. For a text's exact value, it is refused with the constraint the bound is named for, and no
count, where the suite states it so (below). This README names each option of a format that bounds a
run of digits, and the reason a run out of bounds gives, under the heading
`## The bounds of a run of digits`, outside this contract, in a table of `Option`, `Of` and
`Reason`: the option in backquotes, the formats, each in backquotes, and the reason, a reason of a
read, in backquotes. The hub's checker holds the table and the bounds its `check.py` names to each
other. A hub whose formats bound no run of digits has no such section.

The parser that writes `written` is made with the case's options, each bound that `written` breaks
lifted: a `max_length` on the text, which the case sets or which holds by its default, to the
format's ceiling (A limit), since no parser of the format is made with more, and any other bound
that the case sets, a `min_length`, a `length`, a bound on a run of digits or of a text's exact
value, left out. It writes exactly `written`, and reads `written` back as the value read (Accepted).
Where `written` is longer than the ceiling, no parser can be made that reads it; where this README
states no ceiling for the case's options, as where each row of the format in the table of ceilings
names a `with` option the case does not set, the case has no figure to lift `max_length` to; and
where it breaks a bound but `max_length` that holds by its default, the case states no figure to
lift the default to: then the reader asks the refused write alone, and no parser is asked to write
`written` or to read it back. A length that this README says counts the value judges no spelling,
and is no part of this exception: the value read is the value written. The ceiling is this
exception's alone: the read again of a value refused for a constraint, and its write again, take
none (Refused, with a constraint).

A bound may judge a text's exact value where the value read is rounded, as a step does: a text that
is a multiple of the step may be read as a value whose own text is not. This README names each such
option of a format under the heading `## The bounds of a text's exact value`, outside this contract,
in a table of `Option` and `Of`: the option in backquotes, and the formats, each in backquotes. Such
a bound has no default. The hub's checker holds the table and the bounds its `check.py` names to
each other, and faults such a bound that has a default. For an accepted case that sets such a bound
and holds `written`, the parser made with the case's options but that one writes exactly `written`,
and reads it back as the value read (Accepted), and the write under the case's options follows the
rule of a write: it refuses as the read of `written` under those options refuses. The suite states
that read. Where the write is refused, it holds a case of the same format and options whose `input`
is that `written`, and whose `refused` is that bound alone. A reader looks for it by its format, its
options and its text among the cases refused for that bound: the accepted case itself, whose
`written` may be its `input`, is none, and nor is a case of another format or of other options.
Where there is one so refused, the reader expects the write of the value read refused for that
constraint, and compares no count; where there is none, the write writes `written`. A reader
computes no step. Where the hub gives its own `write`, the hub's checker holds that each accepted
case whose value it refuses for such a bound has that case.

**A write of a text.** For every case with `input`, a port that has a write of a text asks it of the
parser the case is asked of. Where the case is accepted, the write appends the input exactly as
given: not `accepted`, and not `written`. Where it is refused, the write refuses as the read does,
with the same reason and index, or the same constraint and `count`, and no count where the case
holds none. A case with `octets` asks no write of a text. A write of a range of a larger text counts
a refusal's index from the larger text's start, as a read of a range does; a caller's refusal handed
the range's text alone is handed the index into that text (Indexes and lengths). Which of this
README's formats a port's write of a text answers for is the hub's `docs/surface.md`'s to say. A
format whose value holds its text as given may be written by this write alone: where this README
says so of the format, and not of each case, no case of the format holds `written` or `value`, and a
port's write of its value is asked as the write of that text.

The suite asks a write of a value only of a value a read gives or a `value` case states. A hub
states, for each constraint of a format that writes a value, that a write of a value can break, at
least one `value` case refused for it, and the hub's checker holds it, so that a write that skips a
judgement of its format fails. The write again of a value refused for a constraint on the value
reaches such a write too. A write that skips a judgement only on a path that no case reaches passes
still, and a port's own tests hold it. This README lists each constraint of a format that writes a
value that no write of a value can break, and why, under the heading
`## The constraints no write breaks`, outside this contract, in a table of `Constraint`, `Of` and a
last cell that says why: the constraint in backquotes, and the formats, each in backquotes. No
`value` case is refused for one, and the hub's checker holds both. A README with none has no such
section.

**A write by parts.** Which parts a write takes, and in which types, is each port's own, as a
read's value function is, and no case states them. A port that has a write by parts asks it of
every case whose value its parts can be made from, a `value` or the value read, and holds it to the
case's answer. Parts that make no value, as a month of 13, are the port's own to refuse.

**One answer.** A refused write writes nothing: the text it appends to holds what it held before,
and a destination of octets the octets it held. Every write a port asks of a case gives the case's
one answer, through a host type, its parts, a destination of octets and the write of a text alike,
and the check of a write answers true exactly where the write succeeds.

**A host type that holds less than the value.** A write of a host type that holds less than the
value, as an instant holds no offset, is asked only of the values that type holds exactly, and of
each of those it gives the case's one answer. A value the type cannot hold exactly is no question of
that write: the reader asks it of the port's other writes. A read into such a type is held to the
part of `accepted` that the type holds. What the type loses, and how a caller keeps it, is in the
hub's `docs/differences.md`, as this README says for the format.

**A reader's own tests.** A port's reader proves each comparison it makes, by its own tests and
not by the suite. For each kind of answer it compares, a test gives it a planted answer of that
kind, wrong, in place of the port's, and the reader fails it: the verdict, the reason, the index,
the constraint, the kind of the refusal, the count, the bound where the port's refusal carries
one, the value read, the text written, the check of a write, and a refused write that appends to
its sink. A comparison that no planted answer fails compares nothing. The tests show, too:

- the name a reader records for each question is taken from the call it makes, and the names are
  held to the format's public surface both ways, by reflection, or where a language has none, by
  reading the source or the documentation's data in a test;
- each case is held to the set of entry points its shape must be asked through, and the suite to a
  tally of them;
- each entry point answering wrongly alone fails the reader;
- a ranged entry point is asked inside a larger text, with text on either side, and planted reading
  from the larger text's start and to its end, under each host type it is asked of;
- a caller's refusal, given where the port takes one, is proved to be the one that refuses;
- the end a write into octets answers is planted wrong, and fails the reader;
- a sink that holds text before an accepted write keeps it, and a write that clears it first fails
  the reader;
- every loop of the reader, and of the port's own tests, that advances by an answer of the library
  ends whatever the library answers, and a test plants each answer that would keep it going: a start
  before the last end, an end not past its start, and an end past the range. A fault of the library
  fails a case by name, and does not hang the run or exhaust its memory;
- the case a reader takes as the partner of a bound of a text's exact value is one refused for that
  bound: an accepted case whose `written` is its `input` is not taken for its own partner, and a
  case of another format or of other options is not taken;
- this README's sections are checked inside the entry point that every test uses.

**A writer's reason** is a reason this README lists under the heading `## The writer's reasons`, and
nothing else makes one. The hub lists there each reason a write gives for a value that no read of
the format gives: a year past 9999 where the form has four digits, a lone surrogate in a token. A
name is a writer's reason and a reason of a read only where it is the same fault in both, as a
magnitude past the library's range is, and it then takes a row, and a write gives it as a writer's
reason (The kind of a write's refusal). A reason of a read that a write gives for a value some read
gives, as a digit the case's options bound, takes none. The list is outside this contract and apart
from the reasons of a read, in a table of `Reason`, `Of` and `What is wrong`: the reason in
backquotes, then the formats it is of, each in backquotes. A hub whose formats have none says
`No format of this library has a writer's reason.` in its place. A case refused for a writer's
reason states no index (Indexes and lengths). Each that a case states is a capability of its own
name (Capabilities), and a reason of a read that is no writer's reason is none. The hub's checker
holds the table to the suite: each reason is a writer's reason of each format its row names, a
`value` of each is refused for it, but where its row says no case (below), and each writer's reason
of a format has a row. A reason a port's write gives only for a host value that no value of this
README's shape can state, as an offset with seconds where the shape holds minutes, is no writer's
reason of the suite and has no row: the hub's `docs/differences.md` names it, and the port's own
tests hold it. A value the shape can state is no
such value, however rare: its reason takes a row and a case.

A reason whose value no file of the suite can hold, as a value of more octets than a file is let be,
has a row whose last cell begins `no case:`, with the colon, and then says why. No case states it,
it marks no capability, and no port declares it; the hub's checker holds that no `value` is refused
for it. Each port's own tests hold it, as the hub's `docs/adding-a-port.md` says: the greatest value
written, the next refused for the reason, and the refusal holding nothing of the value. The checker
cannot tell a value no file can hold from a case no one has written. The mark is for the first
alone.

**A refusal's figures** are stated by rule, and only a length's count by a key. A length's bound is
the option the constraint names, as the case sets it or by the default this README states. A limit's
bound is the figure of this README's list of limits (A limit). A bound on the value is the option as
the case sets it, and so is a figure this README states of an option, as an integer's width. A
reader holds a port's count and its bound to these where the port's refusal carries them. Every
library's own refusal for a length carries its count beside its bound, so every port's refusal
carries the count, but a refusal for a length of two units that the value written out broke and the
text did not, which carries the absent figure; a port whose refusal does not carry it yet declares
`count` (Capabilities). The hub's checker holds a count to break its bound, and, where the length
counts the text, to be the code points of the case's text. Of a length of two units it holds a
read's refusal to hold the text's code points where the text breaks the bound and no count where the
text is within it, and a write's to hold a count that breaks the bound. It cannot count the value's
own unit, an identifier after its form or the octets an encoded text decodes to, nor the text a
refused write would have written, nor a run of digits. It cannot judge a `value` by a bound on the
value, set or by default. A hub's `check.py` may give a format its own means of a write, `write`,
and the checker then holds every `value` case of the format to it, both ways: whether it is written
or refused, the reason or the constraint, the text and the count. Without one, a `value` written
past a bound on the value, as a count of seconds past its default `max`, passes it. What else the
checker cannot see, the hub's own `check.py` holds where it can.

What a refusal carries, by this contract, is its reason and its index, or no index where the
reason names no place (Indexes and lengths); or its constraint, and a length's count. A port's own
refusal may also carry three things more that its format hands a caller's refusal beside the text
and its range: the format's form, a host's reason, and a UUID's variant and version bits. It may
carry nothing more of what a caller's refusal is handed, and no case states the three. A refusal
holds nothing of the input, in every port, and is safe to log. Its message states the reason, the
index, counted from the start of the text, and a length or a count. No message, field or cause holds
a character or an octet of the input, quoted or otherwise: no field returns the text, and no
refusal keeps a host's error as its cause. An argument the caller gave, a limit, an index or a code
point, is outside the rule, and so are the three. None of them is a character or an octet of the
input. A UUID's version is four bits of the value and its variant up to three: they are facts of
the value the constraint judged, and the rule against holding the input is of its characters and
octets. A caller that shows its text quotes it itself, with ltr8-unicode-units' quotation. The
words of a message are each port's own, and no case states them. Raising anything else, a refusal
of another type or reason, or any abnormal end, fails the case. A case passes when all of this
holds. Where this README allows a port another answer, a rule that names the port's entry in the
hub's `docs/differences.md` and allows that and nothing wider, a reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask, or a part of an answer some cases state, that a port may
be unable to give. A case's content marks each capability it asks, and there are six kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case holding a text written as an array of code points, anywhere.
- a writer's reason, named as the reason is: a `value` case refused for that reason, one of its
  format's writer's reasons, a reason of a read too or not. A port whose value cannot hold what the
  writer refuses for that reason lacks it. A `value` refused for a reason of a read that is no
  writer's reason marks none.
- `write_options`: a `value` case holding an option that this README's list of the writer's
  options does not hold for its format. The list is under the heading `## The writer's options`,
  outside this contract, in a table of `Option` and `Of`: the option in backquotes, then the
  formats whose every port's write takes it, each in backquotes. It holds only options this README
  listed as a writer's at version 2. A hub with none says
  `No option of this library is a writer's.` in its place. The hub's checker holds the list and
  the writer's options its `check.py` names to each other. A port whose write takes no options
  lacks `write_options`.
- a capability of the hub's own, which its README states in one sentence: what in a case's content
  marks it, and what a port lacks that cannot ask it.
- a capability of an answer: `write_reasons`, which a `value` case that is refused marks, and
  `count`, which a refusal holding `count` marks. A port lacks `write_reasons` whose write's
  refusal carries no reason or constraint as data, and `count` whose refusal for a length carries
  no count. A read's refusal for a length of two units that holds no count marks nothing.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. The two capabilities of an answer have their rows in every README, at 0 where
no case marks one. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other, but a capability of an answer skips no case: a
reader whose port declares `write_reasons` holds every refused write, of a case or asked by a rule
above, to the verdict alone, and one whose port declares `count` compares no count. A port may
declare a capability of an answer whatever the suite marks, since the rules above ask refused
writes and counts of cases that mark neither. A declaration of any other capability that marks no
case of the suite fails the reader, and so does a skip that no declaration marks. No other case is
skipped.

## A limit

A limit is a refusal that no option moves (`docs/limits.md` of ltr8-io-standards): its receiver
must store the value another way, or use another reader. The case format has no kind of refusal for
it.

- The hub's README lists its limits under `## The limits`, outside this contract. A table of
  `Refusal`, `Reads`, `What it holds` and `Bound` has a row for each: the reason or constraint in
  backquotes, and the formats it applies to. A hub with no limit says `No refusal of this library
  is a limit.` in its place. A second table, of `` `max_length` of ``, `Default` and `Ceiling`,
  gives the ceiling of each format that holds a `max_length`, eight times its default. A row's
  first cell names its formats, each in backquotes, and may go on with `with` and one or more
  options, each in backquotes, each an option of each of its formats: its default and its ceiling
  are then a case's only where the case sets each of those options, to other than `false`.
- A limit is a refusal of a read: its remedy is another reader. A writer's reason that is no
  reason of a read is no limit, and a row of one is a fault. A write refused for a limit's
  constraint, or for a limit's reason that is no writer's reason, gives the port's limit refusal,
  as its read does. A write that meets what a read calls a limit, where its name is a writer's
  reason of the format, gives it as a writer's reason (The kind of a write's refusal).
- A case refused for a limit states its refusal as any other: a `reason`, or a `constraint`.
- A reader maps the list onto its port's kind of refusal, and the cases need no other key. A
  limit's bound is the figure the list states. A refusal for a `max_length` at its ceiling holds
  its `count` as every refusal for a length does.
- A `max_length` past its ceiling builds no parser: a case that sets one holds no `input`, `octets`
  or `value`, and is refused its options. So no parser reads a text longer than the ceiling of a
  `max_length` on the text, and none writes one: a case states of such a text a refusal alone, of a
  read, of a write of a value, or of the write of the value read where its `written` is past the
  ceiling (Judging a case, A spelling out of bounds).
- The hub's checker holds the list to the suite: each reason or constraint is one of each format
  the row reads, and a text of each format is refused with it; each ceiling is eight times its
  default, and each option a row names after `with` is one of its formats; each format with a
  `max_length` has a row, whose default the hub's `check.py` names; and a case that sets a
  `max_length` past its ceiling holds no subject.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Where such a choice is met within a family of the standard's
answers, this README lists it instead, under the heading `## The choices`, in a table of one row a
choice whose last cell names, each in backquotes, the ids of the cases that rest on it; the hub's
checker holds each id to the suite. A hub with no such choice has no such section. Every other
answer is the standard's.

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
- a format, an option, a reason or a constraint this README does not list for the format; a writer's
  reason that is no reason of a read of the format, beside `input` or `octets`;
- a `count` beside a refusal that is not for a length, or a refusal for a length without one, but
  a read's of a length of two units that the text is within, where a `count` is the fault;
- an id not of the form `FAMILY.NAME` of its file's family, or an id that appears twice.

A fault in a file fails the reader. Whether it goes on to judge that file's well-formed cases is
its own choice; it judges every other file.

## What a reader reports

A reader reports how many files it read, how many cases it ran, how many passed, how many it
skipped for each capability its port declares, each capability of an answer it declares, each
fault with its file, and, for each case that failed, its id and what differed: the expected and
the actual verdict, reason, index, constraint, count, value or text, and the entry point that
answered so, a write among them. It passes only when no case failed and the
suite held no fault.
<!-- common: end -->

## The formats

A JSON Pointer here is text and tokens. No case holds a document, and no format evaluates a
pointer against one: section 4's evaluation and section 7's error handling are an application's.

| Format | Reads | Writes | RFC 6901 |
|---|---|---|---|
| `pointer` | a pointer's text, from text or from its UTF-8 octets | the text of tokens, held to its lengths | section 3 |
| `fragment` | a URI fragment identifier, from text or from its ASCII octets | the fragment of tokens, held to its lengths | section 6 |
| `array-index` | one reference token, decoded | nothing | section 4 |

Every accepted case of `pointer` and `fragment` holds `written`, the text the format made with the
case's options writes for the value read, and every `value` case of them is written by the format
made with its `options`, or with none. `array-index` answers questions of a token and reads no
text: its input is a token as a value holds it, and every case of it is accepted, a token that is
no array index answered so, not refused.

A write that a reader asks is a format's write, the format of no option among them. A port's writer
of a pointer the caller already holds, outside a format, is not one. It takes no format and no
option, and gives one of the two texts of that pointer, its pointer's text or its fragment. That
text is the value's own: it is held to no length, and a reader asks it of no `value` case, though it
may use it to compare a value read. Whether the host spells such a writer as a method, a free
function or a conversion decides nothing, and the five ports are alike. They are the Java's
`text()`, `toString()` and `fragment()`, the TypeScript's value itself and
`jsonPointerFragment(pointer)`, the Python's `str(pointer)` and `fragment()`, the Go's
`string(pointer)` and `Fragment(pointer)`, and the Rust's `as_str()` and `to_fragment()`. Where a
host's pointer type can hold what is no pointer, or a token that no text spells, such a writer may
refuse it. The Go's `Fragment` scans the pointer first, so it refuses `jsontext.Pointer("abc")` (A
value that is no pointer), and a pointer whose octets are no UTF-8 for `ENCODING`, with a
`*SyntaxError` of a reason and an index. That refusal is the port's own, held by its own tests. This
is the manager's reading of the contract's rule that a port's plain writes agree with its format of
no option; the owner has not ruled on it. So `choice-length-limit.pointer.written.1` and
`choice-length-limit.fragment.written.1`, refused by the defaults, are asked of the format's write.

### The value

The value of `pointer` and `fragment` is the pointer's reference tokens, in order: an array of
strings, each a token decoded, with no escape and no percent-encoding. `[]` is the empty pointer
and `[""]` the pointer of one empty token. `accepted` and `value` are such arrays, and a port's
value equals one where it holds the same tokens in the same order. No token of a pointer read
holds a lone surrogate, so no `accepted` holds one. A `value` may: a token that holds one is
written as its code points (`["a", [55296]]` is two tokens), and its write is refused for the
writer's reason `LONE_SURROGATE`, with no index and no `written` (The writer's reasons).

A list of tokens is always a pointer: every sequence of code points is a token, and every list of
tokens has a text. So a write of a `value` is refused for two things alone, `LONE_SURROGATE` and a
length (The length of a text). A reader makes its port's value from the tokens and writes it
through every write of the format the case is asked of. Where the port's pointer cannot hold a
token with a lone surrogate, as the Java's `JsonPointer`, whose making refuses one, the pointer is a
host type that holds less than the value (the contract's A host type that holds less than the
value): its write is not asked of such a case, and the port's write by tokens is, which gives
`LONE_SURROGATE`. That the making refuses is the port's own, and its own tests hold it.

A port whose token is octets, as Go's `string` is, holds no lone surrogate and can be given a token
that is no UTF-8. It refuses to make that pointer, with no index, and never writes another
character in the octets' place. No case states one, since a case's token is a text: it is a value
no value of this README's shape can state, so its refusal is no writer's reason of the suite
(The writer's reasons), and the port tests it for itself. In a language whose token is UTF-8
always, as Rust's `str` is, the making of a pointer refuses nothing.

### A value that is no pointer

A port whose pointer is a text, as the Go's `jsontext.Pointer` is a `string`, can be given a value
of that type that is no pointer: `jsontext.Pointer("abc")`. It is no value of this README's shape,
since a list of tokens is always a pointer, and no `value` case states one. A write of it is a write
of a text, not of a value. Of `pointer`, the text it writes is the text given, where a read takes
it, and it refuses as the read refuses that text, with the read's reason and index or its
constraint and `count`: the contract's A write of a text, asked of every `input` case of `pointer`,
refused ones among them, where the port's `docs/surface.md` row says its write answers so. Of
`fragment`, the text given is a pointer's and the text written a fragment's, so no `input` case of
either format states it: the refusal is the port's own, held by its own tests and named in
[`../../docs/differences.md`](../../docs/differences.md). An index it carries is into the text
given, which the contract lets a write's refusal name and no reader compares.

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
  character as itself, under every option. No option of this library changes what the grammar
  reads, so none admits a `~` or a `/` unescaped, and none changes a write's spelling. A pointer
  has exactly one text, so the text written is the text read, of the same length: no length a
  read keeps refuses the write of its pointer. Where a port's value is the pointer's text, the
  writer given the value read is that text written again from its tokens.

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
  tokens it reads to are the same. The fewest encodings are the fewest code points, so the fragment
  written is never longer than a fragment read of the same tokens, and may be shorter, which a
  `min_length` the read keeps may refuse (The length of a text).

### The length of a text

`pointer` and `fragment` each hold the length of the text they read to two options, before any
character is read, and the text they would write to the same two. A case states them in its
`options`, and each is an integer.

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
option and no index, and holding the text's code points as its `count`: of octets, the code points
they decode to, each maximal subpart of an ill-formed sequence one. The refusal is a constraint on
the text, so no value is judged by it.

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

The lengths hold a write as they hold a read. The text a write would write, in its format's form,
is held to them, and a write whose text breaks one is refused for that option, naming no index,
with the code points of the text it would have written as its `count`, and writes nothing. The
count is of the text as it would be written: a separator one, `~0` and `~1` two each, and in a
fragment each character it encodes three for each octet of its UTF-8. So `é` counts one in a
pointer and six in a fragment, and `😀`, beyond U+FFFF, one and twelve: a token of 700 of `😀` is a
pointer of 701 code points, written by default, and a fragment of 8,401, refused by default.
The limit is the format's, on reading and on writing. Making a pointer from its tokens is not
limited, and neither is the text a pointer gives of itself (The formats). `array-index` is asked of
a token a caller holds, and has no option.

Each case asks one format. A `value` case of `pointer` is written as a pointer, and one of
`fragment` as a fragment, each by the format made with the case's options. No case reads in one
form and writes in the other: a pointer read from a fragment and written as a pointer's text is a
`value` of `pointer`, judged by that format's options alone, and its text may be within a bound
that its fragment broke, or the other way. The groups `choice-length-limit.pointer.write-wide` and
`choice-length-limit.fragment.write-wide` state the same tokens under the same options in both
forms, many of them written in one and refused in the other: `.4`, of `😀` under a `max_length` of
2, is written as a pointer of 2 code points and refused as a fragment of 13, and `.12`, of `é` under
a `min_length` of 7, refused as a pointer of 2 and written as a fragment of 7.

A pointer's text is the one it has, so a value read is written in the text it was read from, and
no length the read kept refuses its write. A fragment's is the spelling with the fewest encodings,
never longer than the one read and sometimes shorter. Two accepted cases state a `written` that a
length of their own breaks, the contract's spelling out of bounds:
`choice-length-limit.fragment.as-written.6` and `choice-length-limit.fragment.as-written.7`. A
reader expects the write of each value read refused for `min_length`, with the code points of
`written` as its `count`.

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

- the writer of the format made with the case's options, given the pointer read, writes exactly
  `written`, but where the case is a spelling out of bounds (The length of a text), and `written`
  read again by the case's format, under its `max_length` and no `min_length`, is the same
  pointer;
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
| `ENCODING` | `pointer`, `fragment` | in a text, a lone surrogate; in octets, and in the octets a fragment stands for, a sequence that is not well-formed UTF-8 | the surrogate; the first octet of that sequence, which in a fragment is the character that writes it, the `%` where it is encoded |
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

A write of a value names no index (Judging a case, in the contract above). Its refusal for a
reason of a read is never asked: a list of tokens is always a pointer, so a write gives
`LONE_SURROGATE` or a length, and a reason of a read only as the write of a text does.

## The writer's reasons

A write refuses a value that no text of its form spells, for this reason, and names no index:

| Reason | Of | What is wrong |
|---|---|---|
| `LONE_SURROGATE` | `pointer`, `fragment` | a token that holds a lone surrogate, which is no character: no pointer's text holds one, and no UTF-8 encodes one for a fragment |

`LONE_SURROGATE` is a writer's alone: no read gives it. A read of a text that holds a lone surrogate
refuses it for `ENCODING`, a reason of a read, at the surrogate; a token to write that holds one is
refused for `LONE_SURROGATE`, with the port's refusal for a value it cannot write, which
[`../../docs/surface.md`](../../docs/surface.md) names. The Java's
`JsonPointerTextException.Reason`, and the `reason` of the TypeScript's and the Python's
`JsonPointerTextError`, give it by this name.

It is judged first, before the lengths, whatever the case's options (the contract's The rule of a
write): a value with no text has no length to judge. `choice-lone-surrogates.pointer-value-first`
and `choice-lone-surrogates.fragment-value-first` hold it: `.1` of each under the default
`max_length`, which the text would break, `.2`, `.3` and `.6` under a `max_length` set below it,
`.4` under a `min_length` set above it, `.5` under both, and `.7` under a `max_length` the text
would keep. A port that judged a length first would refuse `.1` to `.6` for that length.

Every case of it is a `value` whose token is written as its code points, so each marks
`lone_surrogates` too (The capabilities). A port whose string cannot hold a lone surrogate lacks
both capabilities: it has no value to refuse, and skips the same 30 cases by either declaration.

A token of octets that are no UTF-8, which a Go `string` holds, is a value that no value of this
README's shape can state, since a case's token is a text: its refusal is no writer's reason of the
suite and has no row (the contract's A writer's reason).
[`../../docs/differences.md`](../../docs/differences.md) names it, and the port's own tests hold
it.

## The writer's options

A write takes both options of its format, `min_length` and `max_length` (The length of a text). No
option was a writer's at version 2 of the case format, when a write was not limited:

No option of this library is a writer's.

A `value` case holding any option marks `write_options` (The capabilities).

## The capabilities

`write_options` marks a `value` case that holds an option, since no option is a writer's (The
writer's options). `write_reasons` and `count` are capabilities of an answer, which skip no case: a
port that declares `write_reasons` is held to the verdict alone of every write refused, and one that
declares `count` compares no count.

| Capability | Cases | A port lacks it where |
|---|---:|---|
| `octets` | 522 | it reads no octets |
| `lone_surrogates` | 136 | its string cannot hold a lone surrogate, or is octets |
| `LONE_SURROGATE` | 30 | its token cannot hold a lone surrogate, so it has no value to refuse |
| `write_options` | 108 | its write takes no options |
| `write_reasons` | 85 | its write's refusal carries no reason or constraint as data |
| `count` | 148 | its refusal for a length carries no count |

Each port's declarations are in [`../../docs/differences.md`](../../docs/differences.md).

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
| [`choice-length-limit`](choice-length-limit.json) | 299 | Texts at the length limit and past it in code points, by default, set lower, set higher and to its upper bound, and below and at a least length, in ASCII and beyond it, well formed and not, a lone surrogate one, and octets that are no UTF-8, a maximal subpart one; options that admit nothing; writes held to the same lengths, counted in the text they would write, at each bound, inside it and past it, through escapes and encodings, and beyond ASCII and U+FFFF in both forms | this README, The length of a text |
| [`choice-lone-surrogates`](choice-lone-surrogates.json) | 74 | A lone surrogate in each place of a pointer's text, alone and with other faults, and in a token to write, refused before any length | this README, The text, The value and The writer's reasons |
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
| Total | 4,031 | | |

Every verdict, every value and every text written in the suite is computed twice: by
`../tools/write_cases.py`'s own scan, written from this README with its own UTF-8 decoder, and by
regular expressions written from the ABNF of RFC 6901 sections 3 and 4 and RFC 3986 section 3.5,
with Python's UTF-8 codec and `urllib.parse`'s `unquote_to_bytes` and `quote`, which share nothing
with it. The reason and the index are computed twice too: the second time from where the regular
expression stops matching and where the codec stops decoding. A case is written only where the two
agree. RFC 6901 names no reason and no index; they are this README's. The length of a text written
is counted twice, as the code points of the text both means write and as a sum over the tokens'
characters of what each is written as. `../tools/check.py` holds every `value` case to a third
means, its own `write`: a pointer's text spelled by regular expressions and a fragment's by
Python's `str.encode`, the README's defaults stated again, and the order of a write.

## Disputed cases

`../disputed/` holds the cases on which a port and this suite differ, out of the suite until the
owner rules. There are none, and the directory is absent: no port disputes a case.

## The tools

They are in [`../tools/`](../tools/) and need Python 3.11 or later and nothing else.

```bash
python3 conformance/tools/write_cases.py        # writes the families and the disputed cases
python3 conformance/tools/write_cases.py --check
python3 conformance/tools/check.py              # the contract, the formats, the writes, the writer
python3 conformance/tools/check.py --cases DIR  # another directory, without the writer
python3 conformance/tools/ltr8cases.py plant --kind answer --out DIR  # a copy with wrong answers
python3 conformance/tools/ltr8cases.py plant --kind layout --out DIR  # a copy with breaches
python3 conformance/tools/ltr8cases.py plant --kind write --out DIR   # faults of version 3's parts
ruff check conformance/tools           # the lint, by tools/ruff.toml; it needs ruff
ruff format --check conformance/tools  # the layout, by the same
```

`ltr8cases.py` and `ruff.toml` are ltr8-io-standards' shared code, copied byte for byte; they are
changed there and synced. A new case goes at the end of its group in `write_cases.py`, so that no
id moves; a new family is a new file here, written by the tool, with its row in the table above.
