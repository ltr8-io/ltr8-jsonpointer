# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a row is a question, asked
of every port, and a column is a port's name for it. An empty cell says the port has no such entry
point. A name a port adds or changes is added or changed here in the same change. Before a port's
first version its names are free; after it, a rename is a major version.

The names of the Java and the TypeScript are those of each port's first implementation. **The
columns of the Python, the Go and the Rust are a proposal**: none of the three is written. Each is a
start for the port's writer, who changes a name here where the language asks for another. What is
proposed beside the names is below, under What is proposed.

The conformance contract's entry points are among the rows. The two options are on a text and not on
a value, so no port judges a value by them.

## The value

| Question | Java | TypeScript | Python, proposed | Go, proposed | Rust, proposed |
| -------- | ---- | ---------- | --- | --- | --- |
| A pointer | `JsonPointer`, a class holding its tokens | `JsonPointer`, its text under a branded type | `JsonPointer`, a class that does not change | `Pointer`, a struct that holds the text | `JsonPointer`, a struct that holds the text |
| The pointer of no token | `JsonPointer.EMPTY` | `EMPTY_JSON_POINTER`, the empty string | `JsonPointer()` | `Pointer{}`, the zero value | `JsonPointer::default()` |
| A pointer from its tokens | `JsonPointer.of(String...)`, `JsonPointer.of(List<String>)` | `jsonPointerFromTokens(tokens)` | `JsonPointer(tokens)`, of any iterable of `str` | `FromTokens(tokens...)`, and an `error` | `JsonPointer::from_tokens(tokens)`, which refuses nothing |
| Its tokens, decoded | `pointer.tokens()`, an immutable `List<String>` | `jsonPointerTokens(pointer)`, a new `string[]` | `pointer.tokens`, a tuple of `str` | `pointer.Tokens()`, a new `[]string` | `pointer.tokens()`, an iterator of `Cow<str>` |
| How many tokens, and the one at an index | `pointer.size()`, `pointer.token(index)` | `jsonPointerTokens(pointer).length`, `jsonPointerTokens(pointer)[index]` | `len(pointer.tokens)`, `pointer.tokens[index]` | `len` and an index of those, the language's | `.count()` and `.nth(index)` of those, the language's |
| Without its last token | `pointer.parent()`, which throws `IllegalStateException` for the pointer of no token | `jsonPointerParent(pointer)`, `undefined` for the pointer of no token | `pointer.parent`, `None` for the pointer of no token | `pointer.Parent()`, and whether there is one | `pointer.parent()`, an `Option<JsonPointer>` |
| With one more token | `pointer.child(token)` | `jsonPointerChild(pointer, token)` | `pointer.child(token)` | `pointer.Child(token)`, and an `error` | `pointer.child(token)`, which refuses nothing |
| Equality | `equals`, `hashCode` | `===` | `==`, `hash` | `==`, the language's | `Eq`, `Hash` |

## A pointer's text

| Question | Java | TypeScript | Python, proposed | Go, proposed | Rust, proposed |
| -------- | ---- | ---------- | --- | --- | --- |
| A read that raises a refusal | `JsonPointer.parse(text)` | `parseJsonPointer(text)` | `JsonPointer.parse(text)` | `Parse(text)`, and an `error` | `JsonPointer::parse(text)`, a `Result`, and `FromStr` |
| A read that answers nothing where it refuses | `JsonPointer.tryParse(text)`, an `Optional<JsonPointer>` | `tryParseJsonPointer(text)`, `undefined` where it refuses | `JsonPointer.try_parse(text)`, which answers `None` | | `.ok()` of the `Result`, the language's |
| A read that answers whether | `JsonPointer.isValid(text)` | `isValidJsonPointer(text)` | `JsonPointer.is_valid(text)` | `Valid(text)` | `JsonPointer::is_valid(text)` |
| A read of its UTF-8 octets | `parse(byte[], from, to)`, `tryParse`, `isValid` | the same three functions, given a `Uint8Array` | | `Parse(string(octets))`: a `string` holds any octets | `parse(octets)`, the same read |
| A read of a range of a larger text | `parse(text, from, to)`, `tryParse`, `isValid` | | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start | a slice of the text, whose start an index counts from | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Why and where a text is refused, without raising | `parse(text, start, value, refusal)`: a `JsonPointerRefusal` is handed the reason and the index | `jsonPointerRefusal(text)`, the reason and the index, or `undefined` | | the `error` of every read | the `Err` of every read |
| A read folded over the tokens, with no pointer made | the same `parse`: a `JsonPointerValue` is handed each token | | | | |
| Those two functions bound once | `reader(value, refusal)`, a `JsonPointerReader`: `read` | | | | |
| The refusal function that raises as `parse` does | `JsonPointerRefusal.throwing()` | | | | |
| The text written | `pointer.text()`, `pointer.toString()`, `writeText(StringBuilder)` | the value itself | `str(pointer)` | `pointer.String()` | `pointer.as_str()`, and `Display` |
| The text's UTF-8 octets written, and their count | `writeText(byte[], offset)`, `textOctets()` | | | | `pointer.as_str().as_bytes()`, the language's |

## A URI fragment identifier

| Question | Java | TypeScript | Python, proposed | Go, proposed | Rust, proposed |
| -------- | ---- | ---------- | --- | --- | --- |
| A read that raises a refusal | `JsonPointer.parseFragment(text)` | `parseJsonPointerFragment(text)` | `JsonPointer.parse_fragment(text)` | `ParseFragment(text)`, and an `error` | `JsonPointer::parse_fragment(text)`, a `Result` |
| A read that answers nothing where it refuses | `JsonPointer.tryParseFragment(text)` | `tryParseJsonPointerFragment(text)` | `JsonPointer.try_parse_fragment(text)` | | `.ok()` of the `Result`, the language's |
| A read that answers whether | `JsonPointer.isValidFragment(text)` | `isValidJsonPointerFragment(text)` | `JsonPointer.is_valid_fragment(text)` | `ValidFragment(text)` | `JsonPointer::is_valid_fragment(text)` |
| A read of its ASCII octets | `parseFragment(byte[], from, to)`, `tryParseFragment`, `isValidFragment` | the same three functions, given a `Uint8Array` | | `ParseFragment(string(octets))`: a `string` holds any octets | `parse_fragment(octets)`, the same read |
| A read of a range of a larger text | `parseFragment(text, from, to)`, `tryParseFragment`, `isValidFragment` | | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start | a slice of the text, whose start an index counts from | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Why and where a text is refused, without raising | `parseFragment(text, start, value, refusal)`, `fragmentReader(value, refusal)` | `jsonPointerFragmentRefusal(text)`, the reason and the index, or `undefined` | | the `error` of every read | the `Err` of every read |
| The fragment written | `pointer.fragment()` | `jsonPointerFragment(pointer)` | `pointer.fragment()` | `pointer.Fragment()` | `pointer.to_fragment()`, a `String` |
| The fragment's octets written, and their count | `writeFragment(byte[], offset)`, `fragmentOctets()` | | | | |

A count of octets past an `int` is refused in the Java with `ArithmeticException`, by
`textOctets()`, `fragmentOctets()` and `fragment()`. A write to an array too short for the octets
throws `IndexOutOfBoundsException`, however many they are, and writes nothing.

## The length of a text

Every read above holds its text to the default maximum length, 1,024 octets of UTF-8 for a pointer
and 8,192 for a fragment. A parser made with options holds another.

| Question | Java | TypeScript | Python, proposed | Go, proposed | Rust, proposed |
| -------- | ---- | ---------- | --- | --- | --- |
| A parser of a pointer's text, made from options | `JsonPointer.parser()` ... `.build()`, a `JsonPointerParser` | `jsonPointerParser(options)`, a `JsonPointerParser` | `JsonPointerParser(max_length=..., min_length=...)`, each by keyword | `NewParser(ParserOptions{MaxLength: new(64)})`, and an `error` | `JsonPointerParser::builder()` ... `.build()`, a `Result` |
| A parser of a fragment, made from options | `JsonPointer.fragmentParser()` ... `.build()`, a `JsonPointerParser` | `jsonPointerFragmentParser(options)`, a `JsonPointerParser` | `JsonPointerFragmentParser(max_length=..., min_length=...)` | `NewFragmentParser(ParserOptions{...})`, and an `error` | `JsonPointerParser::fragment_builder()` ... `.build()`, a `Result` |
| The greatest length, 8,192 at most for a pointer and 65,536 for a fragment | `maxLength` | `maxLength` | `max_length` | `MaxLength` | `max_length(n)` |
| The least length | `minLength` | `minLength` | `min_length` | `MinLength` | `min_length(n)` |
| Its reads | `parse`, `tryParse`, `isValid` and `reader`, each in the forms above | `parse`, `tryParse`, `isValid` and `refusal` | `parse`, `try_parse`, `is_valid` | `Parse`, `Valid` | `parse`, `is_valid` |
| Options no parser has | `IllegalArgumentException` from `build()` | `RangeError` | `ValueError`, or `TypeError` for a wrong type | the `error` of `NewParser` and `NewFragmentParser` | `BuildError` from `build()` |

## A token

| Question | Java | TypeScript | Python, proposed | Go, proposed | Rust, proposed |
| -------- | ---- | ---------- | --- | --- | --- |
| Whether a token is an array index | `JsonPointer.isArrayIndex(token)`, and over a range | `isJsonPointerArrayIndex(token)` | `is_array_index(token)` | `IsArrayIndex(token)` | `is_array_index(token)` |
| Its value, to 2^53 - 1 | `JsonPointer.arrayIndex(token)`, a `long`, -1 for none, and over a range | `jsonPointerArrayIndex(token)`, a `number`, `undefined` for none | `array_index(token)`, an `int` or `None` | `ArrayIndex(token)`, an `int64` and whether there is one | `array_index(token)`, an `Option<u64>` |
| Whether a token is `-` | `JsonPointer.isAfterLast(token)`, and over a range | `isJsonPointerAfterLast(token)` | `is_after_last(token)` | `IsAfterLast(token)` | `is_after_last(token)` |

## A refusal

| Question | Java | TypeScript | Python, proposed | Go, proposed | Rust, proposed |
| -------- | ---- | ---------- | --- | --- | --- |
| Text that is no pointer or fragment is refused | `JsonPointerSyntaxException`, an `IllegalArgumentException` | `JsonPointerSyntaxError`, a `SyntaxError` | `JsonPointerSyntaxError` | `*ParseError` | `JsonPointerError::Syntax` |
| Why, and where | `exception.reason()`, `exception.index()` | `error.reason`, `error.index` | `error.reason`, whose type is `Reason`, and `error.index` | `Reason` and `Index` | `reason`, a `Reason`, and `index` |
| The five reasons | `CHARACTER`, `PERCENT`, `ENCODING`, `START`, `ESCAPE` | the same, as strings | the same, as strings | `ReasonCharacter`, `ReasonPercent`, `ReasonEncoding`, `ReasonStart`, `ReasonEscape`, whose text is the suite's | `Character`, `Percent`, `Encoding`, `Start`, `Escape` |
| A text of a length the options refuse | `JsonPointerConstraintException`, an `IllegalArgumentException` | `JsonPointerConstraintError`, a `RangeError` | `JsonPointerConstraintError` | `*ConstraintError` | `JsonPointerError::Constraint` |
| Which option | `exception.constraint()`: `MIN_LENGTH`, `MAX_LENGTH` | `error.constraint`, the same, as strings | `error.constraint`, the same, as strings, whose type is `Constraint` | `Constraint`, whose text is the field's name: `MinLength` or `MaxLength` | `constraint`, a `Constraint`: `MinLength` or `MaxLength` |
| A token to write that holds a lone surrogate is refused | `IllegalArgumentException`, from `of` and `child` | `RangeError`, from `jsonPointerFromTokens` and `jsonPointerChild` | `ValueError`, from `JsonPointer` and `child` | an `error`, from `FromTokens` and `Child`, of a token that is no UTF-8 | none: a `str` is UTF-8 and holds no lone surrogate |

An index counts each port's own unit: UTF-16 units of a string and octets of an array, in the Java
and the TypeScript. A reader converts it to the cases' code points.

Either refusal of a text is a `JsonPointerError`, a `ValueError`, in the Python as proposed.

## What is proposed

The types are decided: a text is each language's own, and a pointer is a small type of the
library's. The rest is proposed.

**A pointer has exactly one text, so the type may hold the text alone.** Two are equal where their
texts are, which makes one a key of a map with no more work, and the empty text is the pointer of no
token. The tokens are decoded when they are asked for.

**What the host answers rightly, and what it does not.** Each was run over every text of the suite
that has no options and no lone surrogate, 2,321 of a pointer or a fragment, with Python 3.11 and
3.15, Go 1.27.5 and Rust 1.100.

| Question | Python | Go | Rust |
| --- | --- | --- | --- |
| A type for a pointer | none | `jsontext.Pointer`, from Go 1.27: see below | none |
| The tokens of a text already judged | `text.split("/")[1:]`, then `~1` replaced and then `~0` | `strings.Split` and the same two, in that order | `split('/')` and the same two, in that order |
| The index of `ENCODING` in octets | right: `UnicodeDecodeError.start` | right: the first octet where `utf8.DecodeRuneInString` gives `RuneError` of width 1 | right: `Utf8Error::valid_up_to` |
| Reading a fragment | no: `unquote` takes any character, and a `%` without two digits | no: `url.PathUnescape` takes any character | none |
| Writing a fragment | right: `quote` of the text, with ``safe="-._~!$&'()*+,;=:@/?"`` | no: `URL.EscapedFragment` writes `'` as `%27` | none |
| Whether a token is an array index | no: `str.isdigit` takes `٠`, and `007` | none: a byte is compared | no: `parse::<u64>` takes `+1` and `007` |

**The Python.**

- It is imported as `ltr8.jsonpointer`.
- A text is a `str`, and an index counts code points. No read takes `bytes`, which is a `TypeError`,
  so the port declares that it lacks `octets`. It asks the cases of a lone surrogate, in a text and
  in a token to write, since a `str` holds one.
- `JsonPointer("abc")` would be a pointer of three tokens, since a `str` is an iterable of `str`. So
  it is a `TypeError`.
- The length of a text is the octets of its UTF-8. `len(text)` is that number where
  `text.isascii()`, which reads no character of the text. Another text of more characters than the
  limit is past it, and one of fewer is counted.
- An option is unset where it is `None`, and a 0 is set. A `bool` is no number here: it is a
  `TypeError`.

**The Go.**

- A text is a `string`, which holds any bytes, and an index counts bytes. One read serves a text and
  its octets. The port asks the cases of `octets`, and declares that it lacks `lone_surrogates` and
  `ENCODING`.
- A token is a `string` too, so `FromTokens` and `Child` can be given what is no UTF-8. They refuse
  it, for `ENCODING` and with no index. `AppendToken` of `jsontext.Pointer` writes U+FFFD in its
  place, which is another pointer.
- An option is a `*int`, unset where it is `nil`, since a `max_length` of 0 is one that a caller
  sets. Go 1.26 writes one as `new(64)`.
- The package is `jsonpointer`, in the module `github.com/ltr8-io/ltr8-jsonpointer-go`.

**Go 1.27 has a type for a pointer**, `Pointer` of `encoding/json/jsontext`, a `string` by another
name. It holds every pointer exactly. Its `IsValid` gives the suite's verdict of each of the 1,104
texts of a pointer but five, which are past the length limit, and its tokens, its parent and its
writing are right for all 449 accepted. It gives no reason and no index, it reads no fragment, and a
value of it may hold any text, since a conversion judges none. `Pointer` is proposed as a type of
the library's, as is decided, so that the port runs on Go 1.26 and a value of it is always a
pointer. `jsontext.Pointer(pointer.String())` is the other, and no method is needed for it.

**The Rust.**

- A text is anything that gives its bytes, a `str` or bytes that may be no UTF-8, and an index
  counts bytes. One read serves both. The port asks the cases of `octets`.
- A token is a `str`, which is UTF-8 always. So the making of a pointer refuses nothing, and the
  port declares that it lacks `lone_surrogates` and `ENCODING`.
- An option is a `usize`, unset where the builder is not given it. It cannot be given the four the
  suite states below zero; the contract's section The length of a text says what the reader does
  with them.
- The crate needs `alloc` alone.
