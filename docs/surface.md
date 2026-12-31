# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a row is a question, asked
of every port, and a column is a port's name for it. An empty cell says the port has no such entry
point. A name a port adds or changes is added or changed here in the same change. Before a port's
first version its names are free; after it, a rename is a major version.

The names are those of each port's 1.0.0. What goes with the names of the Python, the Go and the
Rust is below, under Beside the names. Every port's `main`, not released, holds a format in place
of its parser, the Java's, the Python's and the Rust's `JsonPointerFormat`, the TypeScript's
`jsonPointerFormat` and the Go's `Format`, whose names are under A write and the formats, below.

The conformance contract's entry points are among the rows. The two options are on a text and not on
a value, so no port judges a value by them: they hold the text a read reads and the text a write
would write.

## The value

| Question | Java | TypeScript | Python | Go | Rust |
| -------- | ---- | ---------- | --- | --- | --- |
| A pointer | `JsonPointer`, a class holding its tokens | `JsonPointer`, its text under a branded type | `JsonPointer`, a class that does not change | `jsontext.Pointer`, the standard library's | `JsonPointer`, a struct that holds the text |
| The pointer of no token | `JsonPointer.EMPTY` | `EMPTY_JSON_POINTER`, the empty string | `JsonPointer()` | `""`, the zero value | `JsonPointer::default()` |
| A pointer from its tokens | `JsonPointer.of(String...)`, `JsonPointer.of(List<String>)` | `jsonPointerFromTokens(tokens)` | `JsonPointer(tokens)`, of any iterable of `str` but a `str` | `FromTokens(tokens...)`, a `jsontext.Pointer` and an `error` | `JsonPointer::from_tokens(tokens)`, which refuses nothing |
| Its tokens, decoded | `pointer.tokens()`, an immutable `List<String>` | `jsonPointerTokens(pointer)`, a new `string[]` | `pointer.tokens`, a tuple of `str` | `pointer.Tokens()`, the host's, an iterator of `string` | `pointer.tokens()`, an iterator of `Cow<str>` |
| How many tokens, and the one at an index | `pointer.size()`, `pointer.token(index)` | `jsonPointerTokens(pointer).length`, `jsonPointerTokens(pointer)[index]` | `len(pointer.tokens)`, `pointer.tokens[index]` | `slices.Collect` of those, then `len` and an index, the language's | `.count()` and `.nth(index)` of those, the language's |
| Without its last token | `pointer.parent()`, which throws `IllegalStateException` for the pointer of no token | `jsonPointerParent(pointer)`, `undefined` for the pointer of no token | `pointer.parent`, `None` for the pointer of no token | `pointer.Parent()`, the host's, itself for the pointer of no token | `pointer.parent()`, an `Option<JsonPointer>`, `None` for the pointer of no token |
| With one more token | `pointer.child(token)` | `jsonPointerChild(pointer, token)` | `pointer.child(token)` | `Child(pointer, token)`, a `jsontext.Pointer` and an `error` | `pointer.child(token)`, which refuses nothing |
| Equality | `equals`, `hashCode` | `===` | `==`, `hash` | `==`, the language's | `Eq`, `Hash` |

## A pointer's text

| Question | Java | TypeScript | Python | Go | Rust |
| -------- | ---- | ---------- | --- | --- | --- |
| A read that raises a refusal | `JsonPointer.parse(text)` | `parseJsonPointer(text)` | `JsonPointer.parse(text)` | `Parse(text)`, a `jsontext.Pointer` and an `error` | `JsonPointer::parse(text)`, a `Result`, and `FromStr` |
| A read that answers nothing where it refuses | `JsonPointer.tryParse(text)`, an `Optional<JsonPointer>` | `tryParseJsonPointer(text)`, `undefined` where it refuses | `JsonPointer.try_parse(text)`, which answers `None` | | `.ok()` of the `Result`, the language's |
| A read that answers whether | `JsonPointer.isValid(text)` | `isValidJsonPointer(text)` | `JsonPointer.is_valid(text)` | `Valid(text)` | `JsonPointer::is_valid(text)` |
| A read of its UTF-8 octets | `parse(byte[], from, to)`, `tryParse`, `isValid` | the same three functions, given a `Uint8Array` | | `Parse(string(octets))`: a `string` holds any octets | `parse(octets)`, the same read |
| A read of a range of a larger text | `parse(text, from, to)`, `tryParse`, `isValid` | | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start | a slice of the text, whose start an index counts from | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Why and where a text is refused, without raising | a parser built with `JsonPointer.parser()…reading(value, refusal)`: a `JsonPointerRefusal` is handed the reason and the index, or the `bound` of a length; its `syntax` and `length` are both required, and `JsonPointerRefusal.of(syntax, length)` takes one function for each, a `JsonPointerRefusal.SyntaxFunction` and a `JsonPointerRefusal.LengthFunction` | `jsonPointerRefusal(text)`, the reason and the index, or `undefined` (the data, a frozen plain `JsonPointerRefusal`, the union of `JsonPointerSyntaxRefusal` and `JsonPointerConstraintRefusal`, whose `bound?` is on a refusal of a length) | | the `error` of every read | the `Err` of every read |
| A read folded over the tokens, with no pointer made | the same parser's `parse(text)`, which begins from the `JsonPointerValue`'s `start()`, or `parse(text, start)`, which answers the `start` given, null included, for the empty pointer on every path, `pointer()`'s too: a `JsonPointerValue` is handed each token; `JsonPointerValue.of(start, token)` makes one of two functions, the second a `JsonPointerValue.TokenFunction`, and `JsonPointerValue.pointer()` is the default | | | | |
| The refusal function that raises as `parse` does | `JsonPointerRefusal.throwing()` | | | | |
| The text written | `pointer.text()`, `pointer.toString()`, `writeText(StringBuilder)` | the value itself | `str(pointer)` | `string(pointer)`, the language's | `pointer.as_str()`, and `Display` |
| The text's UTF-8 octets written, and their count | `writeText(byte[], offset)`, `textOctets()` | | | | `pointer.as_str().as_bytes()`, the language's |

## A URI fragment identifier

| Question | Java | TypeScript | Python | Go | Rust |
| -------- | ---- | ---------- | --- | --- | --- |
| A read that raises a refusal | `JsonPointer.parseFragment(text)` | `parseJsonPointerFragment(text)` | `JsonPointer.parse_fragment(text)` | `ParseFragment(text)`, a `jsontext.Pointer` and an `error` | `JsonPointer::parse_fragment(text)`, a `Result` |
| A read that answers nothing where it refuses | `JsonPointer.tryParseFragment(text)` | `tryParseJsonPointerFragment(text)` | `JsonPointer.try_parse_fragment(text)` | | `.ok()` of the `Result`, the language's |
| A read that answers whether | `JsonPointer.isValidFragment(text)` | `isValidJsonPointerFragment(text)` | `JsonPointer.is_valid_fragment(text)` | `ValidFragment(text)` | `JsonPointer::is_valid_fragment(text)` |
| A read of its ASCII octets | `parseFragment(byte[], from, to)`, `tryParseFragment`, `isValidFragment` | the same three functions, given a `Uint8Array` | | `ParseFragment(string(octets))`: a `string` holds any octets | `parse_fragment(octets)`, the same read |
| A read of a range of a larger text | `parseFragment(text, from, to)`, `tryParseFragment`, `isValidFragment` | | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start | a slice of the text, whose start an index counts from | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Why and where a text is refused, without raising | a parser built with `JsonPointer.fragmentParser()…reading(value, refusal)`, the same refusal and the same reads | `jsonPointerFragmentRefusal(text)`, the reason and the index, or `undefined` (the same) | | the `error` of every read | the `Err` of every read |
| The fragment written | `pointer.fragment()` | `jsonPointerFragment(pointer)` | `pointer.fragment()` | `Fragment(pointer)`, a `string` and an `error` | `pointer.to_fragment()`, a `String` |
| The fragment's octets written, and their count | `writeFragment(byte[], offset)`, `fragmentOctets()` | | | | |

A count of octets past an `int` is refused in the Java with `ArithmeticException`, by
`textOctets()`, `fragmentOctets()` and `fragment()`. A write to an array too short for the octets
throws `IndexOutOfBoundsException`, however many they are, and writes nothing.

## The length of a text

Every read above holds its text to the default maximum length, 1,024 code points for a pointer and
8,192 for a fragment. A parser made with options holds another. Of octets, the length is the code
points they decode to, each maximal subpart of an ill-formed sequence one.

| Question | Java | TypeScript | Python | Go | Rust |
| -------- | ---- | ---------- | --- | --- | --- |
| A parser of a pointer's text, made from options | `JsonPointer.parser()`, a `JsonPointerParser.Builder<JsonPointer>`, ... `reading(value, refusal)`, a `Builder<T>`, ... `.build()`, a `JsonPointerParser<T>` | `jsonPointerParser(options)`, a `JsonPointerParser` | `JsonPointerParser(max_length=..., min_length=...)`, each by keyword | `NewParser(ParserOptions{MaxLength: new(64)})`, and an `error` | `JsonPointerParser::builder()`, a `JsonPointerParserBuilder`, `.min_length(n).max_length(n).build()`, a `Result` |
| A parser of a fragment, made from options | `JsonPointer.fragmentParser()` ... `reading(value, refusal)` ... `.build()`, a `JsonPointerParser<T>` | `jsonPointerFragmentParser(options)`, a `JsonPointerParser` | `JsonPointerFragmentParser(max_length=..., min_length=...)` | `NewFragmentParser(ParserOptions{MaxLength: new(64)})`, and an `error` | `JsonPointerParser::fragment_builder()`, then the same, a `Result` |
| The greatest length, 8,192 at most for a pointer and 65,536 for a fragment | `maxLength` | `maxLength` | `max_length` | `MaxLength`, a field of `ParserOptions` | `max_length(n)` |
| The least length | `minLength` | `minLength` | `min_length` | `MinLength` | `min_length(n)` |
| Its reads | `parse`, `tryParse` → `Optional<T>`, `isValid`, each of text, a range and octets, and `parse(..., start)` | `parse`, `tryParse`, `isValid` and `refusal` | `parse`, `try_parse`, `is_valid`, each with `pos` and `endpos` | `Parse`, `Valid` | `parse`, `is_valid` |
| The options it was made of | | `parser.options`, `maxLength` at its default where it was not given | `parser.max_length`, `parser.min_length`, `None` where not given | | |
| Options no parser has | `IllegalArgumentException` from `build()` | `RangeError`, or `TypeError` for a wrong type | `ValueError`, or `TypeError` for a wrong type | the `error` of `NewParser` and `NewFragmentParser` | `BuildError` from `build()` |

## A token

| Question | Java | TypeScript | Python | Go | Rust |
| -------- | ---- | ---------- | --- | --- | --- |
| Whether a token is an array index | `JsonPointer.isArrayIndex(token)`, and over a range | `isJsonPointerArrayIndex(token)` | `is_array_index(token)` | `IsArrayIndex(token)` | `is_array_index(token)` |
| Its value, to 2^53 - 1 | `JsonPointer.arrayIndex(token)`, a `long`, -1 for none, and over a range | `jsonPointerArrayIndex(token)`, a `number`, `undefined` for none | `array_index(token)`, an `int` or `None` | `ArrayIndex(token)`, an `int64` and whether there is one | `array_index(token)`, an `Option<u64>`, `None` for none |
| Whether a token is `-` | `JsonPointer.isAfterLast(token)`, and over a range | `isJsonPointerAfterLast(token)` | `is_after_last(token)` | `IsAfterLast(token)` | `is_after_last(token)` |

## A refusal

| Question | Java | TypeScript | Python | Go | Rust |
| -------- | ---- | ---------- | --- | --- | --- |
| Text that is no pointer or fragment is refused | `JsonPointerSyntaxException`, an `IllegalArgumentException` | `JsonPointerSyntaxError`, a `SyntaxError` | `JsonPointerSyntaxError` | `*SyntaxError` | `JsonPointerParserError::Syntax` |
| Why, and where | `exception.reason()`, `exception.index()` | `error.reason`, `error.index` | `error.reason`, whose type is `Reason`, and `error.index` | `Reason` and `Index` | `reason`, a `Reason`, and `index` |
| The five reasons | `CHARACTER`, `PERCENT`, `ENCODING`, `START`, `ESCAPE` | the same, as strings | the same, as strings | `ReasonCharacter`, `ReasonPercent`, `ReasonEncoding`, `ReasonStart`, `ReasonEscape`, whose text is the suite's | `Character`, `Percent`, `Encoding`, `Start`, `Escape` |
| A text of a length the options refuse | `JsonPointerConstraintException`, an `IllegalArgumentException` | `JsonPointerConstraintError`, a `RangeError` | `JsonPointerConstraintError` | `*ConstraintError` | `JsonPointerParserError::Constraint` |
| Every refusal of a parse | `JsonPointerParserException`, sealed and abstract, an `IllegalArgumentException`: a `JsonPointerSyntaxException` or a `JsonPointerConstraintException`, and no other; a `switch` over it needs no default | `JsonPointerParserError`, the type `JsonPointerSyntaxError \| JsonPointerConstraintError`, and `isJsonPointerParserError(e)`, a guard that stands for catching the base: `instanceof` narrows over the union, and a later minor version may add a kind, so a caller keeps a default arm | `JsonPointerParserError`, a `ValueError`: a `JsonPointerSyntaxError` or a `JsonPointerConstraintError`, and no other | `ParserError`, an interface that `*SyntaxError` and `*ConstraintError` alone implement, the target of `errors.As`; a type switch over it has a `default` | `JsonPointerParserError`, the enum of `Syntax` and `Constraint`, `#[non_exhaustive]`, so a `match` on it has an arm for the rest |
| Which option | `exception.constraint()`: `MIN_LENGTH`, `MAX_LENGTH`; `exception.bound()`, the figure the text was held to | `error.constraint`, the same, as strings; `error.bound?`, a `number`: the figure a length was held to, absent for every other constraint | `error.constraint`, the same, as strings, whose type is `Constraint`; `error.bound`, the figure a length was held to, an `int`, or `None` for every other constraint | `Constraint`: `ConstraintMinLength` or `ConstraintMaxLength`, whose text is the field's name: `MinLength`; `Bound`, the figure a length was held to, or -1 for every other constraint | `constraint`, a `Constraint`: `MinLength` or `MaxLength`; `bound`, the figure a length was held to, an `Option<usize>`, `None` for every other constraint |
| A token to write that holds a lone surrogate is refused | `IllegalArgumentException`, from `of` and `child` | `RangeError`, from `jsonPointerFromTokens` and `jsonPointerChild` | a plain `ValueError`, from `JsonPointer` and `child`, with no reason and no index: its message says which token | `*TokenError`, from `FromTokens` and `Child`, of a token that is no UTF-8: its `Reason` is `ReasonEncoding`, and its `Token` the place of the first such token, or -1 from `Child` | none: a `str` is UTF-8 and holds no lone surrogate |

An index counts each port's own unit: UTF-16 units of a string and octets of an array, in the Java
and the TypeScript; code points in the Python's 1.0.0, which reads a `str` alone, and on its `main`,
not released, code points of a `str` and octets of octets; and bytes in the Go and the Rust. A
reader converts it to the cases' code points, which the Python's of a `str` is.

Either refusal of a text is a `JsonPointerParserError`, a `ValueError`, in the Python. In the Go
each is a type of its own, a pointer that `errors.As` finds, and each is a `ParserError`, an
interface the two alone implement. In the Rust the two are the members of one enum,
`JsonPointerParserError`. It, `Reason` and `Constraint` are `#[non_exhaustive]`, so a `match` on one
has an arm for the rest. A later version may add a kind of refusal, as it may a reason, so a caller
of the Python, the Go or the Rust keeps a default arm.

## A write and the formats

The suite is written to version 3 of the case format, which states a write under a format's
options ([`../conformance/cases/README.md`](../conformance/cases/README.md), The length of a text
and The writer's reasons). A write of a pointer appends the text that the same format reads back as
the same tokens, and refuses where that read would refuse the text it would write: for a length,
naming the option with the code points of that text as its count, and writing nothing. A write of
tokens refuses a token that holds a lone surrogate for `LONE_SURROGATE`, before any length, with
the port's refusal for a value it cannot write. A write of a text appends the text as given where
the read takes it, and refuses as the read does. The check of a write answers true exactly where
the write writes.

A port's reader asks each `value` case, and each value read, through every write below that its
port has, of the format made with the case's options.

A writer of a pointer the caller already holds, outside a format, gives the value's own text, and
is no write the suite asks. It takes no format and no option, and gives the pointer's text or its
fragment: the rows The text written and The fragment written above, in every port, whether the host
spells it as a method, a free function or a conversion. It is held to no length, and a reader does
not ask it of a `value` case, though it may use it to compare a value read. Where the host's pointer
type holds what is no pointer, or a token that no text spells, it may refuse that, and the refusal
is the port's own. This is the manager's reading of the contract's rule that a port's plain writes
agree with its format of no option; the owner has not ruled on it. The README, The formats, names
each port's. So `choice-length-limit.pointer.written.1` and `choice-length-limit.fragment.written.1`
are asked of the format's write, which refuses them by default.

Every port's `main` has them, not released, the TypeScript's since
ltr8-io/ltr8-jsonpointer-typescript#20 and the Python's since ltr8-io/ltr8-jsonpointer-python#13.
The writes of 1.0.0 take no option and are not limited.

| Question | Java, on its `main`, not released | TypeScript, on its `main`, not released | Python, on its `main`, not released | Go, on its `main`, not released | Rust, on its `main`, not released |
| -------- | ---- | ---------- | --- | --- | --- |
| The format of no option | `JsonPointerFormat.STANDARD`, the text form, and `JsonPointerFormat.FRAGMENT` | `STANDARD_JSON_POINTER_FORMAT`, the text form, and `FRAGMENT_JSON_POINTER_FORMAT` | `JsonPointerFormat.STANDARD`, the text form, and `JsonPointerFormat.FRAGMENT` | `Standard`, the text form, and `StandardFragment` | `JsonPointerFormat::STANDARD`, the text form, and `JsonPointerFormat::FRAGMENT` |
| A format made from options | `JsonPointerFormat.builder()`, `.form(Form.TEXT)` or `.form(Form.FRAGMENT)`, `.minLength(long)`, `.maxLength(long)`, `.readRefusal(...)`, `.writeRefusal(...)`, `.build()`, which throws `IllegalArgumentException` for options no format has | `jsonPointerFormat({ form, minLength, maxLength, readRefusal, writeRefusal })`, `form` `'TEXT'` or `'FRAGMENT'`, each option optional, which throws `RangeError`, or `TypeError` for an option of the wrong type, for options no format has | `JsonPointerFormat(form=..., max_length=..., min_length=..., read_refusal=..., write_refusal=...)`, each by keyword and each optional, `form` `'text'` or `'fragment'`, which raises `ValueError`, or `TypeError` for an option of the wrong type, for options no format has | `NewFormat(Options{Form, MinLength, MaxLength, ReadRefusal, WriteRefusal})`, a `*Format` and an `error`, each field optional, `Form` `FormText` or `FormFragment` and a length a `*int64`; the `error` is of options no format has, and the `*Format` beside it is nil | `JsonPointerFormat::builder()`, `.form(Form::Text)` or `.form(Form::Fragment)`, `.min_length(u64)`, `.max_length(u64)`, `.build()`, a `Result` whose `BuildError` is of options no format has; each is `const` |
| The options it holds | `form()`, `minLength()`, 0 where none was given, and `maxLength()`, the form's default where none was given | `format.options`: `form`, `minLength`, 0 where none was given, and `maxLength`, the form's default where none was given | `fmt.form`, `fmt.min_length`, 0 where none was given, and `fmt.max_length`, the form's default where none was given | `f.Form()`, `f.MinLength()`, 0 where none was given, and `f.MaxLength()`, the form's default where none was given | `form()`, `min_length()`, 0 where none was given, and `max_length()`, the form's default where none was given |
| The greatest `maxLength` its form takes: 8,192 of the text form and 65,536 of the fragment form | `maxLengthCeiling()`, a `long` | | | | |
| A read that raises a refusal, of a text, a range and octets | `readJsonPointer`, `readString`, `readValue` | `read`, `readString`, `readValue`, each of a `string` or a `Uint8Array`, whole or `from` to `to` | `read`, `read_str`, `read_value`, each of a `str` or octets, whole or `pos` to `endpos` | `Parse`, `ParseString`, and the package's `ParseValue(f, ...)`, each of a `string`, with `Range` of a range of one and `Bytes` of a range of a `[]byte`: an `error` beside the answer | `read`, `read_str`, `read_value`, each of a `str` or octets, a slice where it is a range: a `Result` |
| A read that answers nothing where it refuses | `tryReadJsonPointer`, `tryReadString`, `tryReadValue`, an `Optional` | `tryRead`, `tryReadString`, `tryReadValue`, `undefined` where it refuses | `try_read`, `try_read_str`, `try_read_value`, `None` where it refuses | `TryParse`, `TryParseString`, `TryParseValue`, with their `Range` and `Bytes`, `false` where it refuses | `try_read`, `try_read_str`, `try_read_value`, `None` where it refuses |
| A fold whose last value is the host's null, the last token's or, of the pointer of no token, the start's (ltr8-io-standards `docs/project-model.md`, A format, The reads) | `readValue` and `tryReadValue` throw a `NullPointerException` whose message is `the value function answered null` | `readValue` and `tryReadValue` throw a `TypeError`, of `null` and of `undefined` | `read_value` and `try_read_value` raise a `TypeError` | none: `ParseValue` and `TryParseValue` answer a `nil` beside a nil `error` or `true`, which tell it from a refusal | none: `read_value` answers an `Option`'s `None` as `Ok(None)`, and `try_read_value` as `Some(None)`, which tell it from a refusal |
| A read that answers whether | `isValid` | `isValid` | `is_valid` | `Valid`, `ValidRange`, `ValidBytes` | `is_valid` |
| Why and where a text is refused, without raising | a `ReadRefusal` given to the builder: `syntax(text, from, to, format, reason, index)` and `length(text, from, to, format, constraint, count, bound)` | a `readRefusal` given to `jsonPointerFormat`: `syntax(text, from, to, format, reason, index)` and `length(text, from, to, format, constraint, count, bound)`, each handed the very string or `Uint8Array` the read was given | a `JsonPointerFormat.ReadRefusal` given as `read_refusal`: `syntax(text, pos, endpos, fmt, reason, index)` and `length(text, pos, endpos, fmt, constraint, count, bound)`, each handed the very `str` or octets the read was given | a `ReadRefusal` given in `Options`: `Syntax(text, from, to, f, reason, index)` and `Length(text, from, to, f, constraint, count, bound)`, each handed the very `string` the read was given, or of a `[]byte` a new string of the array to the range's end | the `Err` of every read, of which a caller makes its own error with `map_err` |
| A write of a value | `write(StringBuilder, JsonPointer)` | `write(pointer)`, a `string` | `write(pointer)`, a `str` | `Append(dst, pointer)`, a `[]byte` and an `error` | `write(sink, &pointer)`, to a `String` or a `Vec<u8>`, a `Result` |
| A write of a value into octets | `write(byte[], offset, JsonPointer)`, the index after it: UTF-8 of a pointer, ASCII of a fragment | | | `Append(dst, pointer)` itself: UTF-8 of a pointer, ASCII of a fragment | `write` to a `Vec<u8>`: UTF-8 of a pointer, ASCII of a fragment |
| A write by parts | `write(StringBuilder, List<? extends CharSequence>)`, of the tokens decoded | `writeParts(tokens)`, of the tokens decoded, a `string` | `write_value(tokens)`, of the tokens decoded, a `str` | `AppendTokens(dst, tokens)`, of the tokens decoded | `write_parts(sink, &tokens)`, of the tokens decoded |
| A write of a text | `write(StringBuilder, String)`, of the text of the format's form as given | `writeString(text)`, of the text of the format's form as given | `write_str(text)`, of the text of the format's form as given | `AppendString(dst, text)`, of the text of the format's form as given | `write_str(sink, text)`, of the text of the format's form as given |
| The check of a write | `isWritable(JsonPointer)`, `isWritable(List)`, `isWritable(CharSequence)` | `isWritable(pointer)`, `isWritableParts(tokens)`, `isWritableString(text)` | `is_writable(pointer)`, `is_writable_value(tokens)`, `is_writable_str(text)` | `Writable(pointer)`, `WritableTokens(tokens)`, `WritableString(text)` | `is_writable(&pointer)`, `is_writable_parts(&tokens)`, `is_writable_str(text)` |
| Why a write is refused, without raising | a `WriteRefusal` given to the builder: `syntax(text, format, reason, index)` of a text, `length(format, constraint, count, bound)` of every write, handed no text, and `unwritable(format, reason)` of tokens | a `writeRefusal` given to `jsonPointerFormat`: `syntax(text, format, reason, index)` of a text, `length(format, constraint, count, bound)` of every write, handed no text, and `unwritable(format, reason)` of tokens | a `JsonPointerFormat.WriteRefusal` given as `write_refusal`: `syntax(text, fmt, reason, index)` of a text, `length(fmt, constraint, count, bound)` of every write, handed no text, and `unwritable(fmt, reason)` of tokens | a `WriteRefusal` given in `Options`: `Syntax(text, f, reason, index)` of a text and of a value that is no pointer, `Length(f, constraint, count, bound)` of every write, handed no text, and `Unwritable(f, reason, token)` of tokens | the `Err` of every write |
| A write refused for a length | `JsonPointerConstraintException`, its `constraint()`, its `bound()` and its `count()`, the code points of the text it would have written; the `WriteRefusal`'s `length` is handed the count | `JsonPointerConstraintError`, its `constraint`, its `bound` and its `count`, a `number` each, the code points of the text it would have written; the `writeRefusal`'s `length` is handed the count | `JsonPointerConstraintError`, its `constraint`, its `bound` and its `count`, an `int` each, the code points of the text it would have written, the last of its `args`; the `WriteRefusal`'s `length` is handed the count | `*ConstraintError`, its `Constraint`, its `Bound` and its `Count`, an `int64` each, the code points of the text it would have written; the `WriteRefusal`'s `Length` is handed the count | `JsonPointerParserError::Length`, its `constraint`, its `bound` and its `count`, a `u64` each, the code points of the text it would have written |
| A value with no text: `LONE_SURROGATE` | `JsonPointerTextException`, an `IllegalArgumentException` and no `JsonPointerParserException`, whose `reason()` is `JsonPointerTextException.Reason.LONE_SURROGATE`, from `write(StringBuilder, List)` alone: `JsonPointer.of` refuses such a token, so no `JsonPointer` holds one | `JsonPointerTextError`, a `RangeError` and no `JsonPointerParserError`, whose `reason` is `LONE_SURROGATE`, from `writeParts` alone: `jsonPointerFromTokens` refuses such a token, and `write` refuses a string cast to `JsonPointer` that holds one with a `TypeError`, as it refuses any string that is no pointer | `JsonPointerTextError`, a `ValueError` and no `JsonPointerParserError`, whose `reason` is `'LONE_SURROGATE'`, from `write_value` alone: `JsonPointer(tokens)` refuses such a token with a plain `ValueError`, so no `JsonPointer` holds one | none: a token is bytes, and holds no lone surrogate. `AppendTokens` refuses a token that is no UTF-8 with a `*TokenError` of `TokenReasonEncoding`, which no case states | none: a token is a `str`, which holds no lone surrogate |

Every library's own refusal for a length carries its count beside its bound, by the family's rule.
The Java's `JsonPointerConstraintException` does, as `count()`, and so do the TypeScript's
`JsonPointerConstraintError`, as `count`, and, on their `main`, the Python's, as `count`, the last
of its `args`, the Go's `*ConstraintError`, as `Count`, and the Rust's
`JsonPointerParserError::Length`, as `count`. A port's reader compares a count through what its
port carries ([`differences.md`](differences.md), Capability declarations).

The Java's write of a text, `write(StringBuilder, String)`, is of its format's form: a pointer's
text of `STANDARD`, a fragment of `FRAGMENT`, and so are the TypeScript's `writeString`, the
Python's `write_str`, the Go's `AppendString` and the Rust's `write_str`. So the contract's A
write of a text asks it of every `input` case of the case's format. A value that is no pointer,
which a Go `jsontext.Pointer` can be, is a write of a text, and never a `value` case (the README, A
value that is no pointer).

## What the host answers

A text is each language's own. A pointer is the standard library's `jsontext.Pointer` in Go, which
starts the port at Go 1.27, and a small type of the library's in Python and in Rust, whose standard
libraries have none.

**A pointer has exactly one text, so the type may hold the text alone.** Two are equal where their
texts are, which makes one a key of a map with no more work, and the empty text is the pointer of no
token. The tokens are decoded when they are asked for.

**What the host answers rightly, and what it does not**, is in the table. Each "right" was run over
the suite at hub commit `f700473`, with Python 3.11.18 and 3.15.3, Go 1.27.5 and Rust 1.100.1. The
run took the cases with no options and no lone surrogate: the 813 lists of tokens that the suite
accepts or writes, and their texts; the 431 octets of a pointer that it refuses for `ENCODING`; and
the 578 fragments that it writes. Each "no" is shown by the example its cell gives, on the same
versions.

| Question | Python | Go | Rust |
| --- | --- | --- | --- |
| A type for a pointer | none | `jsontext.Pointer`, from Go 1.27, whose methods are right: see below | none |
| The tokens of a text already judged | `text.split("/")[1:]`, then `~1` replaced and then `~0` | `strings.Split` and the same two, in that order | `split('/')` and the same two, in that order |
| The index of `ENCODING` in octets | right: `UnicodeDecodeError.start` | right: the first octet where `utf8.DecodeRuneInString` gives `RuneError` of width 1 | right: `Utf8Error::valid_up_to` |
| Reading a fragment | no: `unquote` takes any character, and a `%` without two digits | no: `url.PathUnescape` takes any character, and `url.Parse` a space, `\|`, `[` and `^` | none |
| Writing a fragment | right: `quote` of the text, with ``safe="-._~!$&'()*+,;=:@/?"`` | no: `URL.EscapedFragment` writes `'` as `%27` where the `URL` was built from a `Fragment`, and as itself where it was parsed | none |
| Whether a token is an array index | no: `str.isdigit` takes `٠`, and `007` | none: a byte is compared | no: `parse::<u64>` takes `+1` and `007` |

## Beside the names

**The Python.**

- It is imported as `ltr8.jsonpointer`, of the package `ltr8-jsonpointer`. `ltr8` is a namespace
  package that the libraries of the family share.
- A text is a `str`, and an index counts code points. At 1.0.0 no read takes `bytes`, which is a
  `TypeError`, so the port declares that it lacks `octets`. On its `main`, not released, a format's
  read takes octets too, `bytes`, a `bytearray` or a `memoryview` of bytes, the type `Octets`, whose
  index counts octets, and the port declares that it lacks nothing: its runner asks the 522 cases of
  `octets` at the commit it pins. It asks the cases of a lone surrogate, in a text and in a token to
  write, since a `str` holds one.
- **A text, a token and the tokens are given by place alone**, and each option by keyword alone:
  `JsonPointer(tokens=...)` is a `TypeError`.
- `JsonPointer("abc")` would be a pointer of three tokens, since a `str` is an iterable of `str`. So
  it is a `TypeError`.
- **A token that holds a lone surrogate is a plain `ValueError`**, and no `JsonPointerParserError`:
  no text was read, so there is no reason and no index. A caller who catches
  `JsonPointerParserError` does not catch it.
- `pos` and `endpos` are held to the text: one below 0 is 0, and one past the end is the end,
  however large. The length judged is the part's.
- A `JsonPointer` holds the text alone, and decodes its tokens each time they are asked for. It does
  not change, it pickles, and it has no `len`. So the pointer of no token is true, and `try_parse`,
  and on the port's `main` a format's `try_read`, is compared with `None`.
- The length of a text is its code points, a lone surrogate one: the part's `endpos - pos`, with
  nothing read. Of octets, on the port's `main`, it is the code points they decode to, counted by
  ltr8-unicode-units before they are decoded, each ill-formed part of UTF-8 one.
- **A read of a fragment that holds an escape takes memory**, up to ten times its octets. The
  dearest is one of `=` signs, of which 65,536 octets take 656 KB. A fragment with no escape, or a
  pointer of ASCII, takes next to none beyond the text it answers.
- An option is unset where it is `None`, and a 0 is set. A `bool` is no number here, and neither is
  a `float`: each is a `TypeError`. Two parsers of a kind are equal where they were made of the same
  options. One given the default as its `max_length` admits what one with none admits, and is not
  equal to it. On the port's `main`, not released, two formats are equal where their form, the
  lengths in force and their refusals are, so one given the default as its `max_length` is equal to
  one given none.
- The message of a refusal holds no character of the text. The traceback of one that was caught
  holds the text, as any exception's does.

**The Go.**

- A text is a `string`, which holds any bytes, and an index counts bytes. At 1.0.0 one read serves
  a text and its octets; on the port's `main`, not released, a format reads a `string` and a range
  of a `[]byte`, `ParseBytes` and the reads beside it. The port asks the cases of `octets`, and
  declares that it lacks `lone_surrogates` and `LONE_SURROGATE`, where at 1.0.0 it declared
  `lone_surrogates` and the writer's `ENCODING`.
- A token is a `string` too, so `FromTokens` and `Child` can be given what is no UTF-8, and so can a
  format's `AppendTokens` on the port's `main`. They refuse it, for `ENCODING`, with a
  `*TokenError`: it says which token, or -1 for the one token of `Child`, and has no index of a
  text. On the port's `main` its `Reason` is the `TokenReason` `TokenReasonEncoding`, and at 1.0.0
  the `Reason` `ReasonEncoding`.
- An option is a pointer, unset where it is `nil`, since a `max_length` of 0 is one that a caller
  sets. At 1.0.0 it is a `*int`, which Go writes as `new(64)`; on the port's `main` it is a
  `*int64`, written `new(int64(64))`.
- **The zero `Parser` panics where it reads**: it reads neither a pointer nor a fragment. It is also
  what stands beside the `error` of `NewParser` and `NewFragmentParser`, so a caller who ignores
  that error meets the panic. Two parsers cannot be compared with `==`, which does not compile. On
  the port's `main` the zero `Format` panics where it is used, `NewFormat` answers a nil `*Format`
  beside its `error`, and two `Format` values cannot be compared with `==`, which does not compile.
- **A read may answer the caller's own text.** `Parse` does, and so does `ParseFragment` of a
  fragment that holds no `%`, and on the port's `main` a format's `Parse` of either, and `Fragment`
  of a pointer with nothing to encode. One made from a part of a larger text keeps the larger text
  in memory, and `strings.Clone` of the part frees it.
- `ArrayIndex` gives an `int64`, so a caller compares it with the length of the array before
  converting it to an `int`: 4294967296 converted to an `int` of 32 bits is 0, the first element.
- **A fragment is judged as it was written, and not as `net/url` writes it again.** `url.Parse`
  takes the `/^` that `ParseFragment`, and on the port's `main` `StandardFragment.Parse`, refuses,
  and `EscapedFragment` then writes `/%5E`, which is read. The text to judge is `RawFragment`, or
  `EscapedFragment()` where that is empty.
- The package is `jsonpointer`, in the module `ltr8.io/jsonpointer`.

**A pointer in Go is `jsontext.Pointer`**, of `encoding/json/jsontext`, a `string` by another name,
which holds every pointer exactly. The port defines no type for one, and adds as functions what the
type lacks.

What the type does rightly is the host's, and the port does not write it again. `Tokens`,
`LastToken`, `Parent` and `Contains` were right for each of the 813 lists of tokens of the same
run, and `==` is equality. `IsValid` gave the suite's verdict of the 947 texts of a pointer that
it states with no options and no lone surrogate, but five, which are past the maximum length. It
gives no reason and no index.

What the port adds is the rest:

- `Parse` and `Valid`, which hold the length and say why and where.
- The fragment, read and written.
- The questions of a token: `IsArrayIndex`, `ArrayIndex` and `IsAfterLast`.
- `FromTokens` and `Child`, the making of a pointer from tokens. `AppendToken` writes U+FFFD for
  octets that are no UTF-8, which makes another pointer in silence. It wrote every token of UTF-8
  rightly.

**A `jsontext.Pointer` may be no pointer**, since a conversion judges nothing, and neither does
`encoding/json` when it reads one: `jsontext.Pointer("abc")` is a value. The port's answers are
these, and its own tests hold them, since no case states one:

| Asked of a value that is no pointer | Answer |
| --- | --- |
| `Parse`, `ParseFragment`, `FromTokens`, and on the port's `main` a format's reads | none is given a pointer, and what each answers with no `error` is always one |
| `Child(pointer, token)` | refused with the `*SyntaxError` of the pointer's text, its reason and its index; the pointer is judged before the token |
| `Fragment(pointer)` | refused with the same `*SyntaxError` |
| a format's `Append(dst, pointer)`, on the port's `main` | refused as the format's read would refuse the text it would write: a `*SyntaxError` at the fault in that text, of a fragment the `%` where an octet is encoded |
| `Parse(string(pointer))`, `Valid(string(pointer))`, and on the port's `main` `Standard.Parse` and `Standard.Valid` of it | what they answer of any text: this is how a caller judges a value, and the host's `IsValid` judges one longer than the default |
| `IsArrayIndex`, `ArrayIndex`, `IsAfterLast` | each is given a token and not a pointer, and refuses nothing |

`Child` and `Fragment` judge the form alone. They hold no length, as no writer outside a format
does: a pointer longer than the default is written in full.

The host's methods refuse nothing, and the port's documentation says so. `Tokens` of `abc` is the
one token `abc`, and of `/~2` the one token `~2`. `AppendToken` of `abc` gives another value that is
no pointer. A value from a conversion or from `encoding/json` is judged before they are asked.
`encoding/json` reads a lone surrogate, or a byte that is no UTF-8, as U+FFFD, which makes a valid
pointer to another member. So `Parse` is given the text itself where the caller has it.

**The Rust.**

- A text is anything that gives its bytes, a `str` or bytes that may be no UTF-8, and an index
  counts bytes. One read serves both, at 1.0.0 and in a format on the port's `main`. The port asks
  the cases of `octets`.
- A read of a `str` never refuses it for `Encoding`, since a `str` is UTF-8. A read of bytes does,
  and so does a read of a fragment, whose percent-encoded octets may be no UTF-8. The port judges
  them through ltr8-unicode-units, which agrees with the host's.
- A token is a `str` too. So the making of a pointer refuses nothing, and neither does a format's
  `write_parts` for a token, on the port's `main`. The port declares that it lacks
  `lone_surrogates` and `LONE_SURROGATE`, where at 1.0.0 it declared `lone_surrogates` and the
  writer's `ENCODING`.
- A `JsonPointer` is made by a read or of tokens, and its field is private, so none holds a text
  that is no pointer. `pointer.tokens()` borrows a token that has no escape.
- An option is a `usize` at 1.0.0, and a `u64` on the port's `main`, unset where the builder is not
  given it. A setter called twice keeps the second. It cannot be given the four the suite states
  below zero; the contract's section The length of a text says what the reader does with them.
- The builders, their setters and `build` are `const`, so a parser with options can be a `static`,
  and so can a format on the port's `main`. Two parsers are equal where they read the same kind of
  text and were made of the same options. One given the default as its `max_length` admits what one
  with none admits, and is not equal to it. Two formats are equal where their form and the lengths
  in force are, so one given the default as its `max_length` is equal to one given none.
- The names are imported from `ltr8_jsonpointer`, of the crate `ltr8-jsonpointer`, which needs
  `alloc` and not the standard library. Its one dependency, ltr8-unicode-units, needs `alloc` too.
