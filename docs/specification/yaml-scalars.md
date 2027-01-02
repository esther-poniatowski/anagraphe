# YAML scalars specification

A plain scalar is a scalar written without quotes. Two versions of YAML resolve a plain scalar by different rules. For example, YAML 1.1 reads the plain `on` as the boolean true, whereas the core schema of YAML 1.2 reads it as a string. Many readers still follow YAML 1.1, among them PyYAML, the usual YAML library of Python. As a result, one file with such a scalar gives different data to a reader of each version. The rules below fix the schema of every reader of Anagraphe and the written form of every scalar. Together, the rules make every YAML file read as the same data in every reader.

## Reading

Anagraphe reads every YAML file with the core schema of YAML 1.2. Section 10.3 of [YAML 1.2.2](https://yaml.org/spec/1.2.2/) defines this schema. The rule covers a record and the frontmatter of a text alike. The core schema resolves each plain scalar to one of the types below. The schema accepts each word below in lowercase, in capitalized form or in uppercase. The capitalized form of `.nan` is `.NaN`.

- null: `null`, `~`, or the empty scalar;
- boolean: `true` or `false`;
- integer: a decimal integer with an optional sign, an octal integer after `0o`, or a hexadecimal integer after `0x`;
- float: a decimal number with a point or an exponent, an infinity `.inf` with an optional sign, or `.nan`;
- string: every other plain scalar.

The core schema holds no type of date, so a day and a moment read as strings.

A reader admits the seven explicit tags of the core schema, and the tag `!` alone:

- the tag of each scalar type above, such as `!!int`, on a scalar;
- `!!seq` on a sequence, and `!!map` on a mapping;
- `!` alone, read on a scalar as `!!str`.

The readers of the two versions build different data from any other tag and from some names of anchors. As a result, a reader refuses a file in two cases:

- an explicit tag outside the core schema, such as `!!merge`, `!!timestamp` or the local tag `!note`;
- an anchor or an alias whose name holds a character other than a letter, a digit, `-` or `_`, such as `&a:`.

## Writing

A writer writes a key or a value plain only when a reader of YAML 1.1 and a reader of YAML 1.2 give it the same value. The characters of the plain string must also keep it one plain scalar in both readers. The writer quotes every other string, and both readers read the quoted string as the same string.

The reader of YAML 1.2 applies the core schema. YAML 1.1 has two sources of types: the [type repository](https://yaml.org/type/) and PyYAML. A plain scalar reads alike only when the core schema gives it the value of each source. For example, the repository reads `y` as a boolean, whereas PyYAML reads it as a string. Conversely, PyYAML reads `1.5_0` as the float 1.5. PyYAML also reads `-.5` as a string, whereas the core schema reads it as a float. The float pattern of the repository also matches forms that name no number, such as `.` and `1.2.3`. Such a form counts as a string under the repository, as PyYAML reads it.

An indicator ends a plain scalar in some positions, and PyYAML refuses a tab that YAML 1.2 admits. As a result, a plain string has six properties. Each plain string:

- holds at least one character, and opens and closes on a character other than a space;
- holds only characters of the printable set of YAML, other than the tab and the byte order mark;
- holds no line break, with `U+0085`, `U+2028` and `U+2029` counted as breaks, as YAML 1.1 counts them;
- opens on a character other than a comma, a backtick and the characters `[]{}#&*!|>'"%@`, and does not open on `---` or `...`;
- opens on `-`, `?` or `:` only before a character other than a space;
- holds `:` only before a character other than a space, and `#` only after a character other than a space.

Inside a flow collection, written between brackets or braces, the characters of a plain string also exclude the characters `[]{}?` and the comma. Such a string opens on a character other than `:`. In a block collection, a string such as `a, b` stays plain.

A writer uses single quotes when every character of the string lies in the printable set of YAML other than the line breaks and the byte order mark. Inside single quotes, the writer doubles each single quote of the string. The writer uses double quotes, with escapes, for every other string.

## Exemption

YAML 1.1 reads a day or a moment as a timestamp. Such a timestamp may stay plain when it names a valid date, in two forms of the standard ISO 8601:

- a day, such as `2026-12-01`;
- a moment in the extended form with the separator `T` and whole seconds, either without an offset or with a numeric offset, such as `2026-12-31T10:00:00+01:00`.

In these two forms, a consumer of YAML 1.1 writes the timestamp back as the original text. As a result, the timestamp of YAML 1.1 and the string of YAML 1.2 carry the same data. A writer quotes every other timestamp of YAML 1.1. For example, `2026-12-31 10:00:00` separates the day from the time with a space, and many consumers write `2026-12-31T10:00:00Z` back with the offset `+00:00`. An impossible day, such as `2026-02-30`, never stays plain, since PyYAML fails on it.

## Plain forms read apart

The readers of the two versions give different values to the following classes of plain scalars. Each written form quotes the scalar, or writes the number in a form with the same value in both readers.

| Plain form | YAML 1.1 | Core schema of YAML 1.2 | Written form |
| --- | --- | --- | --- |
| a boolean word of YAML 1.1 other than `true` and `false`, in any of its cases, such as `no` or `On` | boolean | string | `'on'` |
| a base-60 number, such as `10:00` | integer 600 | string | `'10:00'` |
| a leading zero, such as `017` | octal integer 15 | decimal integer 17 | `'017'`, or `17` for the number |
| `0o17` | string | octal integer 15 | `'0o17'`, or `15` for the number |
| `0b101`, or digits separated by `_`, such as `1_000` or `1.5_0` | integer or float | string | `'1_000'`, or `1000` for the number |
| an exponent without a point, such as `1e5` | string | float | `'1e5'`, or `1.0e+5` for the number |
| a signed number with no digit before its point, such as `-.5` | string, in PyYAML | float | `'-.5'`, or `-0.5` for the number |
| `<<` and `=` | merge key and default value | string | `'<<'` and `'='` |
| a day or a moment outside the two exempt forms, or an impossible day, such as `2026-12-31 10:00:00` or `2026-02-30` | timestamp | string | `'2026-12-31 10:00:00'` |

The two readers read the following forms alike, so these forms stay plain:

- a hexadecimal integer, such as `0x1F`;
- an infinity `.inf` and the value `.nan`;
- the booleans `true` and `false`;
- a form of the float pattern of the repository that names no number, such as `.` or `1.2.3`.

## Conformance

A writer conforms when each plain string of its output reads alike in both readers and has the six properties of a plain string. A checker conforms when it reports each plain scalar that breaks the rule. Each report names the quoted form of the scalar. For one plain scalar, the function `reads_alike` of the Python package `anagraphe_read` decides whether the two readers give it the same value. For one string, the function `scalar` of the same package returns its written form. The functions `readsAlike` and `scalar` of the TypeScript package `@anagraphe/read` answer the same two questions. The [conformance cases](https://github.com/esther-poniatowski/anagraphe/blob/main/specs/conformance/yaml-scalars.yml) fix the result of these functions on each class of the table. Other cases fix the written form of a string for each property of a plain string.
