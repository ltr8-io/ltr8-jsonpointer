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
| Rust | `lone_surrogates`: its text is UTF-8 or bytes, and neither holds one; `ENCODING`, of a token to write: a token is a `str`, which holds none |

The Python and the Go are not written, and declare nothing yet.

## Ones that change an answer

None.

## Ones that change no answer

- **The parent of the pointer of no token.** The Java's `parent()` throws `IllegalStateException`:
  the pointer of no token has no parent, and asking is the caller's error. The TypeScript's
  `jsonPointerParent` answers `undefined` and the Rust's `parent()` answers `None`, each its host's
  idiom for no answer. No case asks for that parent: the suite asks the parent only of a pointer
  with a token.
- **No value of an array index.** The Java's `arrayIndex` answers a `long`, and -1 for a token that
  is no array index or is beyond 2^53 - 1; the TypeScript's `jsonPointerArrayIndex` answers
  `undefined`, and the Rust's `array_index` answers `None`. Each is its host's idiom for no value,
  and the suite states no value for such a token.
- **What a text is differs, and with it what an index counts.** The Java and the TypeScript read a
  text, whose index counts UTF-16 units, and octets, whose index counts octets. The Rust has one
  read of a text and of octets, and counts bytes. The number is the same in each where every
  character before the index is ASCII, as it always is in a fragment. In a pointer's text a
  character beyond ASCII may stand before it: `/é~` is refused for `ESCAPE` at 2 in UTF-16 units and
  at 3 in octets.
- **A part of a larger text is read as each language reads one.** The Java takes `from` and `to`,
  and an index counts from the start of the whole text. The Rust takes a slice, whose start an index
  counts from. The TypeScript has no read of a part.
- **The making of a pointer refuses nothing in the Rust.** Its token is a `str`, which is UTF-8, so
  `from_tokens` and `child` answer a pointer. The Java and the TypeScript refuse a token that holds
  a lone surrogate. `Encoding` is still a reason of the Rust's reads, of octets and of a fragment
  whose octets are no UTF-8.
- **Some entry points are not in every port**, and no answer of the suite needs one.
  - A read that answers nothing where it refuses: the Java and the TypeScript have one, and the Rust
    answers a `Result`.
  - A read folded over the tokens, with no pointer made, and the text and the fragment written into
    a caller's array: the Java alone has them.
