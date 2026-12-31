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
| Python | none: every read of its format takes a `str` or octets |
| Go | `lone_surrogates`: its text is bytes, and a lone surrogate has none in UTF-8; `LONE_SURROGATE`: a token is bytes too, and holds no lone surrogate, so it has no value to refuse |
| Rust | `lone_surrogates`: its text is UTF-8 or bytes, and neither holds one; `LONE_SURROGATE`: a token is a `str`, which holds none, so it has no value to refuse |

Each row is of the port's `main`, not released, which pins `2c12bae`, a commit of the hub's `main`
at version 3 of the case format, and whose reader reads version 3 alone. Of the 4,031 cases there,
the Java, the TypeScript and the Python skip none. The Go and the Rust skip the 136 that
`lone_surrogates` marks, among which are the 30 that `LONE_SURROGATE` marks, and run the other
3,895. At 1.0.0 every port's pin held the suite at version 2, and the Go and the Rust declared the
writer's `ENCODING` where they now declare `LONE_SURROGATE`; the Python's 1.0.0 declared `octets`.

- A port whose write takes no options declares `write_options`, and skips the 108 `value` cases
  that hold one. A port whose write's refusal carries no reason or constraint as data declares
  `write_reasons`, and one whose refusal for a length carries no count declares `count`; these two
  skip no case. No port declares any of the three. The writes of 1.0.0, in every port, took no
  option and were not limited.
- The Java has `JsonPointerFormat`, whose writes take both options and whose refusals carry the
  reason and the constraint as data. Its `JsonPointerConstraintException` carries the count,
  `count()`, as the family's rule asks of every library's own refusal for a length, and its refusal
  functions are handed it. Its `JsonPointer.of` refuses a token with a lone surrogate, so its write
  by tokens is the one asked of a `LONE_SURROGATE` case, and its `JsonPointer` holds less than such
  a value (the README, The value).
- The TypeScript has `jsonPointerFormat`, whose writes take both options and whose refusals carry
  the reason and the constraint as data. Its `JsonPointerConstraintError` carries the count,
  `count`, and its refusal functions are handed it. Its `writeParts` refuses a token with a lone
  surrogate for `LONE_SURROGATE`, and its `jsonPointerFromTokens` refuses to make a pointer of one.
- The Python has `JsonPointerFormat`, whose writes take both options and whose refusals carry the
  reason and the constraint as data. Its `JsonPointerConstraintError` carries the count, `count`,
  the last of its `args`, and its refusals are handed it. Its `write_value` refuses a token with a
  lone surrogate for `LONE_SURROGATE`, a `JsonPointerTextError`, and `JsonPointer(tokens)` refuses
  to make a pointer of one.
- The Go has `Format`, whose writes take both options and whose refusals carry the reason and the
  constraint as data. Its `*ConstraintError` carries the count, `Count`, and its `WriteRefusal`'s
  `Length` is handed it. Its `AppendTokens` refuses a token that is no UTF-8 with a `*TokenError`,
  a value no case states (below).
- The Rust has `JsonPointerFormat`, whose writes take both options and refuse with a
  `JsonPointerParserError`, whose `Length` carries the constraint, the count and the bound. Its
  `write_parts` refuses no token, since a `str` holds no lone surrogate.
- `choice-length-limit.pointer.written.1` and `choice-length-limit.fragment.written.1`, written at
  version 2, are refused for `max_length` at version 3, and every port's format refuses them.

A port that changes its declarations states them here.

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
  whose index counts code points, and octets, whose index counts octets. The Go reads a `string`,
  which holds any bytes, and a `[]byte`, and the Rust anything that gives its bytes, a `str` or
  octets; both count bytes. The number is the same in each where every
  character before the index is ASCII, as it always is in a fragment. In a pointer's text a
  character beyond ASCII may stand before it: `/é~` is refused for `ESCAPE` at 2 in code points and
  in UTF-16 units, and at 3 in octets. A character beyond U+FFFF is one code point, two UTF-16 units
  and four octets.
- **A part of a larger text is read as each language reads one.** The Java takes `from` and `to`,
  and the Python `pos` and `endpos`, and an index counts from the start of the whole text. The Java
  refuses a range that is not in the text, and the Python holds it to the text, as its `re` does.
  The TypeScript's 1.0.0 has no read of a part. Its `main`, not released, takes `from` and `to`,
  and an index counts from the start of the whole text; a range that is not in the text is a
  `RangeError`. The Go's 1.0.0 took a slice, whose start an index counts from. Its `main`, not
  released, takes `from` and `to`, in `ParseRange`, `ParseBytes` and the reads beside them, and an
  index counts from the start of the whole text; a range that is not in the text panics. The Rust
  takes a slice, whose start an index counts from.
- **A token that has no UTF-8 is each language's own.** The Java, the TypeScript and the Python
  refuse to make a pointer of one that holds a lone surrogate, each with its host's plain error for
  a wrong argument, which carries no reason and no index. The suite asks no such making: it asks the
  write of the tokens, which gives `LONE_SURROGATE` (the README, The writer's reasons), and the
  Java's, the TypeScript's and the Python's `main` have that write, not released,
  `JsonPointerFormat.write(StringBuilder, List)`, `format.writeParts(tokens)` and
  `JsonPointerFormat.write_value(tokens)`. The Go's token is bytes, and `FromTokens`, `Child` and,
  on its `main`, not released, a format's `AppendTokens` refuse one that is no UTF-8 with a
  `*TokenError`, whose `Reason` is `TokenReasonEncoding`, the text `ENCODING`; at 1.0.0 it was the
  `Reason` `ReasonEncoding`. No case states a token of bytes, which no value of the suite's shape
  can hold: its refusal is no writer's reason of the suite, and the port's own tests hold it. The
  Rust's token is a `str`, which is UTF-8, so `from_tokens`, `child` and a format's `write_parts`
  refuse nothing for it. `ENCODING` is still a reason of the reads of both, of octets and of a
  fragment whose octets are no UTF-8.
- **In the Go a value of the pointer's type may be no pointer.** The type is the standard library's
  `jsontext.Pointer`, a string that a conversion makes of any text. Its methods judge nothing:
  `Tokens` of `abc` is the one token `abc`. `Child` and `Fragment` judge their pointer first, and
  refuse it as the read of a pointer's text refuses that text, with the reason and an index into
  the pointer's text. On the Go's `main`, not released, a format's `Append` refuses it as the
  format's read would refuse the text it would write. No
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
- **The Go's zero `Format` panics where it is used**, as its zero `Parser` of 1.0.0 panicked where
  it read. Every type there has a zero value, and this one reads neither a pointer nor a fragment:
  it is a fault of the program, and no refusal of a text. No other port has such a value.
- **In the Go a read may answer the caller's own text**, where the text is the pointer's: a format's
  `Parse` of a pointer's text, and of a fragment that holds no `%`. One read from a part of a larger
  text keeps the larger text in memory. The Java and the Python hold the caller's string where they
  read the whole of one, and copy a part, so they keep no larger text. The Rust copies.
- **Some entry points are not in every port**, and no answer of the suite needs one.
  - A read that answers nothing where it refuses: the Java, the TypeScript and the Python have one.
    At 1.0.0 the Go and the Rust answer an `error` and a `Result` alone. On their `main`, not
    released, the Go's format has `TryParse`, which answers `false`, and the Rust's `try_read`,
    which answers `None`, each with the reads beside it.
  - Why and where a text is refused, without raising: the Java's 1.0.0 has a parser's refusal
    function, and the TypeScript's 1.0.0 `jsonPointerRefusal` and `jsonPointerFragmentRefusal`. The
    Go and the Rust answer the refusal as a value, the `error` and the `Err`. The Python's 1.0.0
    has none: a caller catches the `JsonPointerParserError` that `parse` raises. The Java's, the
    TypeScript's, the Python's and the Go's formats on their `main`, not released, hand why and
    where to their read refusal, the Java's `ReadRefusal`, the TypeScript's `readRefusal`, the
    Python's `read_refusal`, a `JsonPointerFormat.ReadRefusal`, and the Go's `ReadRefusal` of its
    `Options`, and raise or return what that answers. The TypeScript's is handed the very string or
    `Uint8Array` the read was given, the Python's the very `str` or octets, and the Go's the very
    `string`, or of a `[]byte` a new string of the array to the range's end. The Rust's format
    takes no refusal: a caller makes its own error of the `Err` with `map_err`.
  - A read folded over the tokens, with no pointer made: the Java, as `readValue`, and on their
    `main`, not released, the TypeScript, as `readValue`, the Python, as `read_value`, the Go, as
    `ParseValue`, and the Rust, as `read_value`, the fold of each given at the read. A fold whose
    last value is the host's null is the caller's fault: the Java's `readValue` and
    `tryReadValue` throw a `NullPointerException`, and the TypeScript's and the Python's a
    `TypeError`, so that a read that answers nothing has refused. The Go's and the Rust's answer
    the fold's `nil` or `None`, which their `error`, `bool`, `Result` and `Option` tell from a
    refusal (ltr8-io-standards `docs/project-model.md`, A format, The reads). No case states a
    fold that answers null.
  - The text and the fragment written into a caller's array: the Java's write into a `byte[]` at
    an offset. On their `main`, not released, the Go's format appends to a caller's `[]byte`, and
    the Rust's to a caller's `String` or `Vec<u8>`.
