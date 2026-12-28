# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

None of them changes an answer.

## Capability declarations

A port declares each capability of the suite it lacks, and its reader skips exactly the cases
those mark ([`conformance/cases/README.md`](../conformance/cases/README.md), The capabilities).

| Port | Declares it lacks |
| ---- | ----------------- |
| Java | none |
| TypeScript | none |
| Python | none, on its `main`, not released: every read of its format takes a `str` or octets; at 1.0.0, `octets`, since every read takes a `str` and none takes octets |
| Go | `lone_surrogates`: its text is bytes, and a lone surrogate has none in UTF-8; `ENCODING`, of a token to write: a token is bytes too, and holds no lone surrogate |
| Rust | `lone_surrogates`: its text is UTF-8 or bytes, and neither holds one; `ENCODING`, of a token to write: a token is a `str`, which holds none |

Each row is of the port at the commit of the suite it pins. The pin of every port but the Java and
the TypeScript holds the suite at version 2 of the case format. The Java's `main`, not released,
pins a commit of the hub's `main` at version 3, and its reader reads version 3 alone. So does the
TypeScript's `main`, not released, at `ed7d53d`, since ltr8-io/ltr8-jsonpointer-typescript#21: it
asks the 4,031 cases there and skips none. At version 3 these change:

- The writer's reason of a token that holds a lone surrogate is `LONE_SURROGATE`, a writer's alone,
  and no longer `ENCODING`, which is a reason of a read only. So the Go and the Rust declare
  `LONE_SURROGATE` where they declared the writer's `ENCODING`. `LONE_SURROGATE` marks 30 cases,
  each of them among the 136 that `lone_surrogates` marks, so together the two skip those 136.
- A port whose write takes no options declares `write_options`, and skips the 108 `value` cases
  that hold one. A port whose write's refusal carries no reason or constraint as data declares
  `write_reasons`, and one whose refusal for a length carries no count declares `count`; these two
  skip no case. The 1.0.0 writes of every port take no option, and none refuses a value of the
  suite's shape as data: none is held to a length, and the Go's refusals of a token that is no
  UTF-8 and of a `jsontext.Pointer` that is no pointer (below) are of values no case states.
- The Java's `main`, not released, has `JsonPointerFormat`, whose writes take both options and
  whose refusals carry the reason and the constraint as data, so it lacks neither `write_options`
  nor `write_reasons`. Its `JsonPointerConstraintException` carries the count, `count()`, as the
  family's rule asks of every library's own refusal for a length, and its refusal functions are
  handed it, so it lacks no `count` either. Its `JsonPointer.of` refuses a token with a lone
  surrogate, so its write by tokens is the one asked of a `LONE_SURROGATE` case, and its
  `JsonPointer` holds less than such a value (the README, The value). It declares neither
  `lone_surrogates` nor `LONE_SURROGATE`.
- The TypeScript's `main`, not released, has `jsonPointerFormat`, whose writes take both options and
  whose refusals carry the reason and the constraint as data. Its `JsonPointerConstraintError`
  carries the count, `count`, and its refusal functions are handed it. So it lacks none of
  `write_options`, `write_reasons` and `count`, and declares none of them. Its `writeParts` refuses
  a token with a lone surrogate for `LONE_SURROGATE`, and its `jsonPointerFromTokens` refuses to
  make a pointer of one. It declares neither `lone_surrogates` nor `LONE_SURROGATE`.
- The Python's `main`, not released, has `JsonPointerFormat`, whose writes take both options and
  whose refusals carry the reason and the constraint as data. Its `JsonPointerConstraintError`
  carries the count, `count`, the last of its `args`, and its refusals are handed it. So it lacks
  none of `write_options`, `write_reasons` and `count`. Its `write_value` refuses a token with a
  lone surrogate for `LONE_SURROGATE`, a `JsonPointerTextError`, and `JsonPointer(tokens)` refuses
  to make a pointer of one. It lacks neither `lone_surrogates` nor `LONE_SURROGATE`.
- The writes of 1.0.0 are not limited, in any port: `choice-length-limit.pointer.written.1` and
  `choice-length-limit.fragment.written.1`, written at version 2, are refused for `max_length` at
  version 3. Every port's format is to come but the Java's, the TypeScript's and the Python's,
  whose writes refuse them.

A port that moves its pin to version 3 states its declarations here.

## Ones that change an answer

None.

## Ones that change no answer

- **The parent of the pointer of no token.** The Java's `parent()` throws `IllegalStateException`:
  the pointer of no token has no parent, and asking is the caller's error. The TypeScript's
  `jsonPointerParent` answers `undefined`, and the Python's `parent` and the Rust's `parent()`
  answer `None`, each its host's idiom for no answer. The Go's is the host's `Parent`, which answers
  the pointer of no token itself. No case asks for that parent: the suite asks the parent only of a
  pointer with a token.
- **No value of an array index.** The Java's `arrayIndex` answers a `long`, and -1 for a token that
  is no array index or is beyond 2^53 - 1; the TypeScript's `jsonPointerArrayIndex` answers
  `undefined`, and the `array_index` of the Python and of the Rust answers `None`. The Go's
  `ArrayIndex` answers 0 and `false`. Each is its host's idiom for no value, and the suite states no
  value for such a token.
- **What a text is differs, and with it what an index counts.** The Java and the TypeScript read a
  text, whose index counts UTF-16 units, and octets, whose index counts octets. The Python's 1.0.0
  reads a `str` and no octets, and counts code points; its `main`, not released, reads a `str`,
  whose index counts code points, and octets, whose index counts octets. The Go and the Rust have
  one read of a text and of octets, and count bytes. The number is the same in each where every
  character before the index is ASCII, as it always is in a fragment. In a pointer's text a
  character beyond ASCII may stand before it: `/é~` is refused for `ESCAPE` at 2 in code points and
  in UTF-16 units, and at 3 in octets. A character beyond U+FFFF is one code point, two UTF-16 units
  and four octets.
- **A part of a larger text is read as each language reads one.** The Java takes `from` and `to`,
  and the Python `pos` and `endpos`, and an index counts from the start of the whole text. The Java
  refuses a range that is not in the text, and the Python holds it to the text, as its `re` does.
  The Go and the Rust take a slice, whose start an index counts from. The TypeScript's 1.0.0 has no
  read of a part. Its `main`, not released, takes `from` and `to`, as the Java does, and an index
  counts from the start of the whole text; a range that is not in the text is a `RangeError`.
- **A token that has no UTF-8 is each language's own.** The Java, the TypeScript and the Python
  refuse to make a pointer of one that holds a lone surrogate, each with its host's plain error for
  a wrong argument, which carries no reason and no index. The suite asks no such making: it asks the
  write of the tokens, which gives `LONE_SURROGATE` (the README, The writer's reasons), and the
  Java's, the TypeScript's and the Python's `main` have that write, not released,
  `JsonPointerFormat.write(StringBuilder, List)`, `format.writeParts(tokens)` and
  `JsonPointerFormat.write_value(tokens)`. The Go's token is bytes, and `FromTokens` and `Child`
  refuse one that is no UTF-8 with a `*TokenError` of `ReasonEncoding`. No case states a token of
  bytes, which no value of the suite's shape can hold: its refusal is no writer's reason of the
  suite, and the port's own tests hold it. The Rust's token is a `str`, which is UTF-8, so
  `from_tokens` and `child` refuse nothing. `ENCODING` is still a reason of the reads of both, of
  octets and of a fragment whose octets are no UTF-8.
- **In the Go a value of the pointer's type may be no pointer.** The type is the standard library's
  `jsontext.Pointer`, a string that a conversion makes of any text. Its methods judge nothing:
  `Tokens` of `abc` is the one token `abc`. `Child` and `Fragment` judge their pointer first, and
  refuse it as `Parse` refuses its text, with the reason and an index into the pointer's text. No
  case states such a value, since a list of tokens is always a pointer: the write of one in the
  text form is a write of a text, which every `input` case of `pointer` asks, and its write as a
  fragment is the port's own, which its own tests hold (the README, A value that is no pointer).
  The Java's, the Python's and the Rust's types are made by a read or of tokens alone, and the
  TypeScript's brand refuses any other string when a program is compiled.
- **In the TypeScript a string cast to the pointer's type may hold a lone surrogate**, which the
  brand does not stop, and which has no UTF-8. On the TypeScript's `main`, not released,
  `jsonPointerFragment` throws a `RangeError` for one, whose message states the index in UTF-16
  units, as `jsonPointerFromTokens` throws for such a token, and a format's `write` throws a
  `TypeError`, as for any string that is no pointer, where `isWritable` answers `false`. No case
  states such a value, and the port's own tests hold it (the README, A value that is no pointer).
- **The Go's zero `Parser` panics where it reads.** Every type there has a zero value, and this one
  reads neither a pointer nor a fragment: it is a fault of the program, and no refusal of a text. No
  other port has such a value.
- **In the Go a read may answer the caller's own text**, where the text is the pointer's: `Parse`,
  and `ParseFragment` of a fragment that holds no `%`. One read from a part of a larger text keeps
  the larger text in memory. The Java and the Python hold the caller's string where they read the
  whole of one, and copy a part, so they keep no larger text. The Rust copies.
- **Some entry points are not in every port**, and no answer of the suite needs one.
  - A read that answers nothing where it refuses: the Java, the TypeScript and the Python have one.
    The Go and the Rust answer an `error` and a `Result`.
  - Why and where a text is refused, without raising: the Java's 1.0.0 has a parser's refusal
    function, and the TypeScript's 1.0.0 `jsonPointerRefusal` and `jsonPointerFragmentRefusal`. The
    Go and the Rust answer the refusal as a value, the `error` and the `Err`. The Python's 1.0.0
    has none: a caller catches the `JsonPointerParserError` that `parse` raises. The Java's, the
    TypeScript's and the Python's formats on their `main`, not released, hand why and where to
    their read refusal, the Java's `ReadRefusal`, the TypeScript's `readRefusal` and the Python's
    `read_refusal`, a `JsonPointerFormat.ReadRefusal`, and raise what that answers. The
    TypeScript's is handed the very string or `Uint8Array` the read was given, and the Python's the
    very `str` or octets.
  - A read folded over the tokens, with no pointer made: the Java, the TypeScript's `main`, not
    released, as `readValue`, and the Python's `main`, not released, as `read_value`, the fold of
    each given at the read.
  - The text and the fragment written into a caller's array: the Java alone has them.
