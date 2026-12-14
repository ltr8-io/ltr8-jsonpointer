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
| Go | `lone_surrogates`: its text is bytes, and a lone surrogate has none in UTF-8; `ENCODING`, of a token to write: a token is bytes too, and holds no lone surrogate |
| Rust | `lone_surrogates`: its text is UTF-8 or bytes, and neither holds one; `ENCODING`, of a token to write: a token is a `str`, which holds none |

The Python is not written, and declares nothing yet.

## Ones that change an answer

None.

## Ones that change no answer

- **The parent of the pointer of no token.** The Java's `parent()` throws `IllegalStateException`:
  the pointer of no token has no parent, and asking is the caller's error. The TypeScript's
  `jsonPointerParent` answers `undefined` and the Rust's `parent()` answers `None`, each its host's
  idiom for no answer. The Go's is the host's `Parent`, which answers the pointer of no token
  itself. No case asks for that parent: the suite asks the parent only of a pointer with a token.
- **No value of an array index.** The Java's `arrayIndex` answers a `long`, and -1 for a token that
  is no array index or is beyond 2^53 - 1; the TypeScript's `jsonPointerArrayIndex` answers
  `undefined`, and the Rust's `array_index` answers `None`. The Go's `ArrayIndex` answers 0 and
  `false`. Each is its host's idiom for no value, and the suite states no value for such a token.
- **What a text is differs, and with it what an index counts.** The Java and the TypeScript read a
  text, whose index counts UTF-16 units, and octets, whose index counts octets. The Go and the Rust
  have one read of a text and of octets, and count bytes. The number is the same in each where every
  character before the index is ASCII, as it always is in a fragment. In a pointer's text a
  character beyond ASCII may stand before it: `/é~` is refused for `ESCAPE` at 2 in UTF-16 units and
  at 3 in octets.
- **A part of a larger text is read as each language reads one.** The Java takes `from` and `to`,
  and an index counts from the start of the whole text. The Go and the Rust take a slice, whose
  start an index counts from. The TypeScript has no read of a part.
- **A token that has no UTF-8 is each language's own.** The Java and the TypeScript refuse one that
  holds a lone surrogate. The Go's token is bytes, and `FromTokens` and `Child` refuse one that is
  no UTF-8 with a `*TokenError`. No case states a token of bytes, and the port's own tests hold it.
  The Rust's token is a `str`, which is UTF-8, so `from_tokens` and `child` refuse nothing.
  `ENCODING` is still a reason of the reads of both, of octets and of a fragment whose octets are no
  UTF-8.
- **In the Go a value of the pointer's type may be no pointer.** The type is the standard library's
  `jsontext.Pointer`, a string that a conversion makes of any text. Its methods judge nothing:
  `Tokens` of `abc` is the one token `abc`. `Child` and `Fragment` judge their pointer first, and
  refuse it as `Parse` refuses its text. The Java's and the Rust's types are made by a read or of
  tokens alone, and the TypeScript's brand refuses any other string when a program is compiled.
- **The Go's zero `Parser` panics where it reads.** Every type there has a zero value, and this one
  reads neither a pointer nor a fragment: it is a fault of the program, and no refusal of a text. No
  other port has such a value.
- **In the Go a read may answer the caller's own text**, where the text is the pointer's: `Parse`,
  and `ParseFragment` of a fragment that holds no `%`. One read from a part of a larger text keeps
  the larger text in memory. The Java holds the caller's `String` where it read the whole of one,
  and copies a part, so it keeps no larger text. The Rust copies.
- **The message of a refusal quotes the text in the Java and the TypeScript**, shortened and with
  its controls escaped. The Go's and the Rust's say what is wrong, and quote nothing.
- **Some entry points are not in every port**, and no answer of the suite needs one.
  - A read that answers nothing where it refuses: the Java and the TypeScript have one. The Go and
    the Rust answer an `error` and a `Result`.
  - A read folded over the tokens, with no pointer made, and the text and the fragment written into
    a caller's array: the Java alone has them.
