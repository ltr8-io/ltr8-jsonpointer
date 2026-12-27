# ltr8-jsonpointer

ltr8-jsonpointer reads and writes JSON Pointer, [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901),
in which a place within a JSON document is written as text.

A JSON Pointer is a string that identifies one value within a JSON document, a sequence of
reference tokens each preceded by `/`, in which `~0` stands for `~` and `~1` for `/`. `/foo/0` is
the first element of the array that is the member `foo`, and the empty string is the whole document.

ltr8-jsonpointer is one library for JSON Pointer in several languages, and every port answers
alike. This repository is the project's hub, and holds what the ports share and none of them owns:
the issues, the conformance suite and the versions, for every language. The documentation of the
ltr8 libraries is published at https://ltr8.io.

A text longer than the default is refused before it is read: 1,024 code points for a pointer, and
8,192 for a fragment. The limits are the library's and no standard's. A caller raises them, to
8,192 and 65,536 at most: [`docs/surface.md`](docs/surface.md) names the option. A longer text takes
a parser of one's own. The limit is the format's, on reading and on writing: a write is held to the
same lengths, counted in the code points of the text it would write. Making a pointer from its
tokens is not limited, and neither is the text a pointer gives of itself.

Every port has released 1.0.0. [`docs/surface.md`](docs/surface.md) gives each question and its name
in each language.

## The ports

| Port       | Repository                                                                            | Package                                                                                      | Released | Minimum runtime               |
| ---------- | ------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- | -------- | ----------------------------- |
| Java       | [ltr8-jsonpointer-java](https://github.com/ltr8-io/ltr8-jsonpointer-java)             | [`io.ltr8:ltr8-jsonpointer`](https://central.sonatype.com/artifact/io.ltr8/ltr8-jsonpointer) | 1.0.0    | Java 21                       |
| TypeScript | [ltr8-jsonpointer-typescript](https://github.com/ltr8-io/ltr8-jsonpointer-typescript) | [`@ltr8/jsonpointer`](https://www.npmjs.com/package/@ltr8/jsonpointer)                       | 1.0.0    | Node 24, or a current browser |
| Python     | [ltr8-jsonpointer-python](https://github.com/ltr8-io/ltr8-jsonpointer-python)         | [`ltr8-jsonpointer`](https://pypi.org/project/ltr8-jsonpointer/)                             | 1.0.0    | Python 3.11                   |
| Go         | [ltr8-jsonpointer-go](https://github.com/ltr8-io/ltr8-jsonpointer-go)                 | [`ltr8.io/jsonpointer`](https://pkg.go.dev/ltr8.io/jsonpointer)                              | 1.0.0    | Go 1.27                       |
| Rust       | [ltr8-jsonpointer-rust](https://github.com/ltr8-io/ltr8-jsonpointer-rust)             | [`ltr8-jsonpointer`](https://crates.io/crates/ltr8-jsonpointer)                              | 1.0.0    | Rust 1.85                     |

This table is the record of what is released, and is changed with each release. Each port's
README says how to install and use it.

## Versions

The ports agree on `MAJOR.MINOR`, and the patch is each port's own. Every port at `1.0.x` has the
same surface and gives the answers of the conformance suite at `1.0`, but for the differences
[`docs/differences.md`](docs/differences.md) lists, and a conformance run that passed between the
commits released. A minor or major version changes what a caller sees, and is released in every port
together: a port with nothing to change still releases the number. A patch is one port's, a fix that
changes nothing of the surface and no answer the suite asks for, and moves no other port's number. A
prerelease is a port's own, spelled as its ecosystem spells one, and claims no alignment with the
other ports. A new port joins at the current `MAJOR.MINOR`, with a patch of its own: normally 0, and
higher where its registry already holds that number. It does so once it passes the suite. The
conformance suite at `MAJOR.MINOR` is this repository at the tag `vMAJOR.MINOR.0`, and a patch moves
no tag here. The table of the ports above records what each port has released.

The first project version is 1.0.0, and every port has released it. This repository is tagged
`v1.0.0` at `abf74c8`.

## Conformance

The conformance suite is kept here, under [`conformance/`](conformance/README.md). It is what "the
ports agree" means. Its stated cases are written, in
[`conformance/cases/`](conformance/cases/README.md); the comparison of ports is not, and the
suite's README says what it is held to.

## No port is the reference

RFC 6901 is. A port is right where it answers as the RFC says, and two ports that disagree are
settled by reading the RFC, never by which was written first or which is published. The suite
finds the disagreement; it does not say who is wrong.

## Reporting a problem

A report about any port, or about the project, is filed at
[ltr8-io/ltr8-jsonpointer/issues](https://github.com/ltr8-io/ltr8-jsonpointer/issues). The ports'
own repositories take no issues.

A useful report of a wrong answer holds the value, the question asked of it, what RFC 6901 says
should happen, what each port you tried did, and the version of each with the runtime it ran on. A
value on which two ports disagree is a report even when you cannot tell which one is wrong. A
place where the documentation is wrong, or a proposal, is filed the same way.

## Contributing

The ports must answer alike, so a change is made by the project across every port at once, from an
issue here. Pull requests from third parties are not accepted, in this repository or in any port:
you contribute by filing an issue. [CONTRIBUTING.md](CONTRIBUTING.md) says what to file and what
happens to it.

## Licence

Copyright (c) 2026, [Litterat Pty Ltd](https://litterat.io).

Apache License 2.0; see [LICENSE](LICENSE).
