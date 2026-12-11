# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a row is a question, asked
of every port, and a column is a port's name for it. An empty cell says the port has no such entry
point. A name a port adds or changes is added or changed here in the same change. Before a port's
first version its names are free; after it, a rename is a major version.

The names are those of each port's first implementation, written in the implementation it is
extracted from. The conformance contract's entry points are among the rows: no format of this
library takes options, so no port makes a parser or judges a value by options.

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
| Why and where a text is refused, without raising | `parse(text, start, value, refusal)`, `reader(value, refusal)`: a `JsonPointerRefusal` is handed the reason and the index | |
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
| Why and where a text is refused, without raising | `parseFragment(text, start, value, refusal)`, `fragmentReader(value, refusal)` | |
| The fragment written | `pointer.fragment()` | `jsonPointerFragment(pointer)` |
| The fragment's octets written, and their count | `writeFragment(byte[], offset)`, `fragmentOctets()` | |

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
| A token to write that holds a lone surrogate is refused | `IllegalArgumentException`, from `of` and `child` | `RangeError`, from `jsonPointerFromTokens` and `jsonPointerChild` |

An index counts each port's own unit: UTF-16 units of a string and octets of an array, in both. A
reader converts it to the cases' code points.
