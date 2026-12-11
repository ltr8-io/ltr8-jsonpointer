# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

Two are listed, and neither changes an answer.

## Capability declarations

A port declares each capability of the suite it lacks, and its reader skips exactly the cases
those mark ([`conformance/cases/README.md`](../conformance/cases/README.md), The capabilities).

| Port | Declares it lacks |
| ---- | ----------------- |
| Java | none |
| TypeScript | none |

## Ones that change an answer

None.

## Ones that change no answer

- **The parent of the pointer of no token.** The Java's `parent()` throws
  `IllegalStateException`: the pointer of no token has no parent, and asking is the caller's
  error. The TypeScript's `jsonPointerParent` answers `undefined`, its host's idiom for no answer,
  as its `tryParse` gives. No case asks for that parent: the suite asks the parent only of a
  pointer with a token.
- **No value of an array index.** The Java's `arrayIndex` answers a `long`, and -1 for a token that
  is no array index or is beyond 2^53 - 1; the TypeScript's `jsonPointerArrayIndex` answers
  `undefined`. Each is its host's idiom for no value, and the suite states no value for such a
  token.
