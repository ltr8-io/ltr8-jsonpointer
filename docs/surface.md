# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a row is a question, asked
of every port, and a column is a port's name for it. An empty cell says the port has no such entry
point. A name a port adds or changes is added or changed here in the same change. Before a port's
first version its names are free; after it, a rename is a major version.

The names are those of each port's first implementation, but for those of a parser with a length
limit, which no port has yet: The length of a text, and its refusal below. The conformance
contract's entry points are among the rows. The two options are on a text and not on a value, so no
port judges a value by them.

## The value

| Question | Java | TypeScript |
| -------- | ---- | ---------- |
| A pointer | `JsonPointer`, a class holding its tokens | `JsonPointer`, its text under a branded type |
| The pointer of no token | `JsonPointer.EMPTY` | `EMPTY_JSON_POINTER`, the empty string |
| A pointer from its tokens | `JsonPointer.of(String...)`, `JsonPointer.of(List<String>)` | `jsonPointerFromTokens(tokens)` |
| Its tokens, decoded | `pointer.tokens()`, an immutable `List<String>` | `jsonPointerTokens(pointer)`, a new `string[]` |
| How many tokens, and the one at an index | `pointer.size()`, `pointer.token(index)` | `jsonPointerTokens(pointer).length`, `jsonPointerTokens(pointer)[index]` |
| Without its last token | `pointer.parent()`, which throws `IllegalStateException` for the pointer of no token | `jsonPointerParent(pointer)`, `undefined` for the pointer of no token |
| With one more token | `pointer.child(token)` | `jsonPointerChild(pointer, token)` |
| Equality | `equals`, `hashCode` | `===` |

## A pointer's text

| Question | Java | TypeScript |
| -------- | ---- | ---------- |
| A read that raises a refusal | `JsonPointer.parse(text)` | `parseJsonPointer(text)` |
| A read that answers nothing where it refuses | `JsonPointer.tryParse(text)`, an `Optional<JsonPointer>` | `tryParseJsonPointer(text)`, `undefined` where it refuses |
| A read that answers whether | `JsonPointer.isValid(text)` | `isValidJsonPointer(text)` |
| A read of its UTF-8 octets | `parse(byte[], from, to)`, `tryParse`, `isValid` | the same three functions, given a `Uint8Array` |
| A read of a range of a larger text | `parse(text, from, to)`, `tryParse`, `isValid` | |
| Why and where a text is refused, without raising | `parse(text, start, value, refusal)`: a `JsonPointerRefusal` is handed the reason and the index | `jsonPointerRefusal(text)`, the reason and the index, or `undefined` |
| A read folded over the tokens, with no pointer made | the same `parse`: a `JsonPointerValue` is handed each token | |
| Those two functions bound once | `reader(value, refusal)`, a `JsonPointerReader`: `read` | |
| The refusal function that raises as `parse` does | `JsonPointerRefusal.throwing()` | |
| The text written | `pointer.text()`, `pointer.toString()`, `writeText(StringBuilder)` | the value itself |
| The text's UTF-8 octets written, and their count | `writeText(byte[], offset)`, `textOctets()` | |

## A URI fragment identifier

| Question | Java | TypeScript |
| -------- | ---- | ---------- |
| A read that raises a refusal | `JsonPointer.parseFragment(text)` | `parseJsonPointerFragment(text)` |
| A read that answers nothing where it refuses | `JsonPointer.tryParseFragment(text)` | `tryParseJsonPointerFragment(text)` |
| A read that answers whether | `JsonPointer.isValidFragment(text)` | `isValidJsonPointerFragment(text)` |
| A read of its ASCII octets | `parseFragment(byte[], from, to)`, `tryParseFragment`, `isValidFragment` | the same three functions, given a `Uint8Array` |
| A read of a range of a larger text | `parseFragment(text, from, to)`, `tryParseFragment`, `isValidFragment` | |
| Why and where a text is refused, without raising | `parseFragment(text, start, value, refusal)`, `fragmentReader(value, refusal)` | `jsonPointerFragmentRefusal(text)`, the reason and the index, or `undefined` |
| The fragment written | `pointer.fragment()` | `jsonPointerFragment(pointer)` |
| The fragment's octets written, and their count | `writeFragment(byte[], offset)`, `fragmentOctets()` | |

A count of octets past an `int` is refused in the Java with `ArithmeticException`, by
`textOctets()`, `fragmentOctets()` and `fragment()`. A write to an array too short for the octets
throws `IndexOutOfBoundsException`, however many they are, and writes nothing.

## The length of a text

Every read above holds its text to the default maximum length, 1,024 octets of UTF-8 for a pointer
and 8,192 for a fragment. A parser made with options holds another.

| Question | Java | TypeScript |
| -------- | ---- | ---------- |
| A parser of a pointer's text, made from options | `JsonPointer.parser()` ... `.build()`, a `JsonPointerParser` | `jsonPointerParser(options)`, a `JsonPointerParser` |
| A parser of a fragment, made from options | `JsonPointer.fragmentParser()` ... `.build()`, a `JsonPointerParser` | `jsonPointerFragmentParser(options)`, a `JsonPointerParser` |
| The greatest length, 8,192 at most for a pointer and 65,536 for a fragment | `maxLength` | `maxLength` |
| The least length | `minLength` | `minLength` |
| Its reads | `parse`, `tryParse`, `isValid` and `reader`, each in the forms above | `parse`, `tryParse`, `isValid` and `refusal` |
| Options no parser has | `IllegalArgumentException` from `build()` | `RangeError` |

## A token

| Question | Java | TypeScript |
| -------- | ---- | ---------- |
| Whether a token is an array index | `JsonPointer.isArrayIndex(token)`, and over a range | `isJsonPointerArrayIndex(token)` |
| Its value, to 2^53 - 1 | `JsonPointer.arrayIndex(token)`, a `long`, -1 for none, and over a range | `jsonPointerArrayIndex(token)`, a `number`, `undefined` for none |
| Whether a token is `-` | `JsonPointer.isAfterLast(token)`, and over a range | `isJsonPointerAfterLast(token)` |

## A refusal

| Question | Java | TypeScript |
| -------- | ---- | ---------- |
| Text that is no pointer or fragment is refused | `JsonPointerSyntaxException`, an `IllegalArgumentException` | `JsonPointerSyntaxError`, a `SyntaxError` |
| Why, and where | `exception.reason()`, `exception.index()` | `error.reason`, `error.index` |
| The five reasons | `CHARACTER`, `PERCENT`, `ENCODING`, `START`, `ESCAPE` | the same, as strings |
| A text of a length the options refuse | `JsonPointerConstraintException`, an `IllegalArgumentException` | `JsonPointerConstraintError`, a `RangeError` |
| Which option | `exception.constraint()`: `MIN_LENGTH`, `MAX_LENGTH` | `error.constraint`, the same, as strings |
| A token to write that holds a lone surrogate is refused | `IllegalArgumentException`, from `of` and `child` | `RangeError`, from `jsonPointerFromTokens` and `jsonPointerChild` |

An index counts each port's own unit: UTF-16 units of a string and octets of an array, in both. A
reader converts it to the cases' code points.
