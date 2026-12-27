# Adding a port

A port is the library in another language: the same questions, answered in that language's idiom.

A new port is written from this repository: the contract,
[`conformance/cases/README.md`](../conformance/cases/README.md), the cases beside it,
[`surface.md`](surface.md) and [`differences.md`](differences.md). No port is the reference, and no
answer is taken from another port's code. A question that these do not answer is an issue here, and
is answered here for every port.

## Before any code

1. **An issue here, labelled `new port`.**
2. **What does the platform give?** List what the language's standard library already does with JSON
   Pointers, with UTF-8 and with percent-encoding. Where it has a type for a JSON Pointer built in,
   that type is the port's value unless [`surface.md`](surface.md) says otherwise for the language;
   an immutable type is preferred. Where the platform has none, or its type cannot hold any JSON
   Pointer exactly, the port defines its own. List also where the platform's own parsers read text
   that RFC 6901 refuses, or say another place: the port answers those questions itself. What
   [`surface.md`](surface.md) says of Python, Go and Rust was run, and is to be run again at the
   versions the port admits. It is the port's first design decision and goes in its `CLAUDE.md`.
3. **How it refuses.** A read refuses with a typed error that carries a stable reason and an index,
   or the option broken. A language that raises has a typed exception, and one that does not returns
   the error: a `Result` in Rust, an `error` in Go. The reason, the index and the option are the
   contract between ports; the message is the port's own. Beside that read a port may have one that
   answers nothing where it refuses, and one that answers a boolean. The empty text is no refusal:
   it is the pointer of no token.
4. **What a text is**, and what an index counts: characters, code units or octets. A character
   beyond ASCII may stand before a refusal in a pointer, so the units part, and the port's reader
   converts its own to the cases'. An option's length is code points in every port, whatever an
   index counts, and of octets each maximal subpart of an ill-formed sequence is one.
5. **The names**, in the language's idiom, as a column of [`surface.md`](surface.md). The
   questions are fixed; a method, a function, a builder or a record is the language's choice. A port
   need not have an entry point for every row, and an empty cell says that it has none. A column
   marked as a proposal is a start and not a ruling: the port changes it here where the language
   asks for another name.
6. **What it will not have**, and why, as entries of [`differences.md`](differences.md).

## The repository

`ltr8-io/ltr8-jsonpointer-<language>`, its directory beside the others, with:

- a `CLAUDE.md` of its own: its build, the checks before a pull request, its conventions, its
  invariants each with the test that holds it, and its release steps. It says the port is managed
  from here. A worker on the port reads that and not this repository's.
- runtime dependencies of the ltr8 family alone: another ltr8 library, and nothing outside it.
- a `README.md` with the siblings' sections, Issues and contributions and the Licence's copyright
  line among them, and a `CONTRIBUTING.md` that points here.
- the `LICENSE` every ltr8 repository carries, and a `NOTICE`.
- a `CHANGELOG.md`, of what each version changed for its users. It names no version until the owner
  has agreed one.
- CI on the oldest runtime the package admits and on the newest released line.

The repository is created with the siblings' settings, on the owner's word: public, Apache-2.0,
issues off, the creation of pull requests restricted to collaborators, and `main` protected so
that it takes only a pull request whose checks passed. Its package's issues URL is this
repository's.

## Joining the suite

The port has a test that reads every case of [`conformance/cases/`](../conformance/cases/) and asks
it of the library, its reader. [`conformance/cases/README.md`](../conformance/cases/README.md) is
all that its author needs.

- It reads the suite at a commit of this repository, pinned by its full SHA in the port. A script of
  the port fetches it, in CI as on a desk. A suite that was not fetched fails the test.
- It reads the version of the case format that the README's line states, 3, and refuses a suite of
  another version.
- It skips no case but those of a capability the port declares it lacks. The declaration is a row of
  [`differences.md`](differences.md), Capability declarations. `write_options` skips the `value`
  cases that hold an option, since no option is a writer's. `write_reasons` and `count` skip
  nothing: a port that declares `write_reasons` holds every refused write to the verdict alone,
  comparing no reason, constraint or kind, and one that declares `count` compares no count.
- It asks every write a case states, through every write of the format made with the case's
  options, and the writes the contract's rules ask of other cases: the write of a text of every
  `input`, and the refused write of each spelling out of bounds that the README lists. A token
  with a lone surrogate is asked of the write by tokens where the port's pointer cannot hold one.
- It does not ask a `value` case of the text that a pointer gives of itself, by an accessor or a
  host's conversion that cannot refuse, such as `text()`, `toString()` or `string(pointer)`. That
  text is the value's own and is held to no length. The reader may still use it to compare a value
  read. A plain function that takes a value and answers a text of the format is a write, and it is
  asked (the README, The formats).
- A wrong answer planted in a copy of the cases is shown to fail it. `ltr8cases.py plant --kind
  answer` makes the copy, and the README's section The tools has the command.
- Its own tests prove each comparison it makes, by a planted wrong answer of each kind in place of
  the port's, which it fails: the verdict, the reason, the index, the constraint, the kind of the
  refusal, the count, the bound where the port's refusal carries one, the value read, the text
  written, the check of a write, and a refused write that appends to its sink (the README, A
  reader's own tests). A comparison that no planted answer fails compares nothing.
- The library's own refusal for a length carries its count beside its bound, in code points of the
  text read or of the text the write would have written ([`surface.md`](surface.md)). A port whose
  refusal does not carry it yet declares `count`, and its reader compares no count.
- The port's own tests hold what no case states:
  - a token that is octets and no UTF-8, given to what makes a pointer and to each write of tokens,
    where the language's string is octets;
  - the making of a pointer of a token with a lone surrogate, where the pointer cannot hold one: it
    refuses, and no pointer holds such a token;
  - the parent of the pointer of no token, and the value of a token that is no array index or is
    past 2^53 - 1, each as `surface.md` says;
  - two pointers that are equal have one hash, where the language has one, and a caller who changes
    the list of tokens he gave or was given changes no pointer;
  - a value that is no pointer, where the type is the host's and can hold one: each function of the
    port that is given a pointer answers of it as `surface.md` says, its write as a fragment among
    them, whose refusal no case states;
  - an option that is no whole number, where the language lets a caller write it;
  - a read of a range of a larger text, where the port has one: what stands before and after the
    range changes no answer, the length is the range's, and an index counts from the start that
    `surface.md` says.

A port is one of the ports when its reader passes every case it is asked, and every difference is
an entry of `differences.md`. The comparison of ports that
[`conformance/README.md`](../conformance/README.md) describes is not written, and a new port writes
no adapter for it.

## Joining the project

1. Its column in [`surface.md`](surface.md), with its mark as a proposal gone; its row in
   `README.md`'s table and in each of `CLAUDE.md` and [`releasing.md`](releasing.md), in place of
   "to be written"; and its option in the issue form.
2. A release candidate through a trusted publisher where the registry has one, with no token stored
   anywhere, approved by the owner. A Go module has no candidate: its tag is as public and as
   lasting as a release's.
3. The release that aligns it, on the owner's word: the current `MAJOR.MINOR`, with a patch of its
   own, normally 0 and higher where its registry already holds that number
   ([`releasing.md`](releasing.md)). The project version is released, so it joins that one.
