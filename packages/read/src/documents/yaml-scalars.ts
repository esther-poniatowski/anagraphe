/**
 * The rule of writing of the YAML scalars specification `docs/specification/yaml-scalars.md`: a
 * writer writes a string plain only when a reader of YAML 1.1 and a reader of the core schema of
 * YAML 1.2 give it the same value, and when its characters meet the conditions of the
 * specification on a plain string. The functions {@link readsAlike} and {@link scalar} decide the
 * rule as the functions `reads_alike` and `scalar` of the Python read side decide it.
 *
 * YAML 1.1 has two sources of types, the type repository (https://yaml.org/type/) and PyYAML, and a
 * plain scalar reads alike only when the core schema gives it the reading of each source: PyYAML
 * omits the booleans `y` and `n` of the repository and reads `-.5` as a string, whereas the
 * repository omits the floats with `_` after the point, such as `1.5_0`. The written form of a
 * string follows the conditions of the specification on its characters, with no parser, so that
 * both read sides write each string alike.
 */
import { isDate, isMoment } from "../calendar.js";
import { coreReading } from "./yaml.js";

/** The type and the value of a plain scalar under one source of the YAML 1.1 types. */
export type Yaml11Reading =
  | { readonly type: "null"; readonly value: null }
  | { readonly type: "bool"; readonly value: boolean }
  | { readonly type: "int"; readonly value: bigint }
  | { readonly type: "float"; readonly value: number }
  | {
      readonly type: "str" | "timestamp" | "merge" | "value";
      readonly value: string;
    };

// The plain scalars of the YAML 1.1 types of the type repository, in its verbatim patterns.
const Y11_NULL = /^(?:~|null|Null|NULL|)$/;
const Y11_BOOL =
  /^(?:y|Y|yes|Yes|YES|n|N|no|No|NO|true|True|TRUE|false|False|FALSE|on|On|ON|off|Off|OFF)$/;
const Y11_TRUE = new Set(["y", "yes", "true", "on"]);
// The booleans of PyYAML, which omits the letters of the repository.
const PYYAML_BOOL =
  /^(?:yes|Yes|YES|no|No|NO|true|True|TRUE|false|False|FALSE|on|On|ON|off|Off|OFF)$/;
const Y11_INT_BASE_2 = /^[-+]?0b[0-1_]+$/;
const Y11_INT_BASE_8 = /^[-+]?0[0-7_]+$/;
const Y11_INT_BASE_10 = /^[-+]?(?:0|[1-9][0-9_]*)$/;
const Y11_INT_BASE_16 = /^[-+]?0x[0-9a-fA-F_]+$/;
const Y11_INT_BASE_60 = /^[-+]?[1-9][0-9_]*(?::[0-5]?[0-9])+$/;
const Y11_FLOAT_BASE_10 = /^[-+]?(?:[0-9][0-9_]*)?\.[0-9.]*(?:[eE][-+][0-9]+)?$/;
const Y11_FLOAT_BASE_60 = /^[-+]?[0-9][0-9_]*(?::[0-5]?[0-9])+\.[0-9_]*$/;
const Y11_FLOAT_INF = /^[-+]?\.(?:inf|Inf|INF)$/;
const Y11_FLOAT_NAN = /^\.(?:nan|NaN|NAN)$/;
// The floats of base 10 of PyYAML, whose pattern differs from that of the repository: `_` may
// separate digits after the point, as in `1.5_0`, and a point without a digit before it takes no
// sign and precedes a digit, so that `-.5` and `._0` are strings.
const PYYAML_FLOAT_BASE_10 =
  /^(?:[-+]?[0-9][0-9_]*\.[0-9_]*(?:[eE][-+][0-9]+)?|\.[0-9][0-9_]*(?:[eE][-+][0-9]+)?)$/;
const Y11_TIMESTAMP =
  /^(?:[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]|[0-9][0-9][0-9][0-9]-[0-9][0-9]?-[0-9][0-9]?(?:[Tt]|[ \t]+)[0-9][0-9]?:[0-9][0-9]:[0-9][0-9](?:\.[0-9]*)?(?:[ \t]*Z|[-+][0-9][0-9]?(?::[0-9][0-9])?)?)$/;

/**
 * The characters that a single-quoted scalar cannot hold, so that a string holding one goes in
 * double quotes: the characters outside the printable set of YAML, the byte order mark, and the
 * line breaks of YAML 1.1, which a quoted scalar folds.
 */
const UNQUOTABLE =
  /[^\t\x20-\x7e\xa0-\u2027\u202a-\ud7ff\ue000-\ufefe\uff00-\ufffd\u{10000}-\u{10ffff}]/u;

/** The indicators on which a plain string cannot open. */
const INDICATORS = new Set(",[]{}#&*!|>'\"%@`");

/** The indicators on which a plain string opens only before a character other than a space. */
const LEADING_INDICATORS = new Set("-?:");

/** The characters that a plain string cannot hold inside a flow collection. */
const FLOW_INDICATORS = /[,[\]{}?]/;

/** Returns the sign of a number and its text after the sign, as the Python read side splits it. */
function signed(text: string): [sign: 1 | -1, body: string] {
  return text.startsWith("-") ? [-1, text.slice(1)] : [1, text.replace(/^\++/, "")];
}

/** Returns the value of the parts of a base-60 number, the first with its separators. */
function sexagesimal(parts: readonly string[]): bigint {
  return parts.reduce((total, part) => total * 60n + BigInt(part.replace(/_/g, "")), 0n);
}

/** Returns the value of an integer of the YAML 1.1 types, `null` for another text. */
function yaml11Int(text: string): bigint | null {
  const [sign, body] = signed(text);
  const factor = BigInt(sign);
  const digits = body.replace(/_/g, "");
  if (Y11_INT_BASE_10.test(text)) return factor * BigInt(digits || "0");
  if (Y11_INT_BASE_2.test(text)) return factor * BigInt(`0b${digits.slice(2) || "0"}`);
  if (Y11_INT_BASE_8.test(text)) return factor * BigInt(`0o${digits.slice(1) || "0"}`);
  if (Y11_INT_BASE_16.test(text)) return factor * BigInt(`0x${digits.slice(2) || "0"}`);
  if (Y11_INT_BASE_60.test(text)) return factor * sexagesimal(body.split(":"));
  return null;
}

/** Returns the value of a float of the YAML 1.1 types; `null` when the text names no number. */
function yaml11Float(text: string): number | null {
  if (Y11_FLOAT_NAN.test(text)) return NaN;
  if (Y11_FLOAT_INF.test(text)) return text.startsWith("-") ? -Infinity : Infinity;
  const [sign, body] = signed(text);
  if (body.includes(":")) {
    const parts = body.split(":");
    const last = parts.pop() ?? "";
    return sign * (Number(sexagesimal([...parts, "0"])) + Number(last.replace(/_/g, "")));
  }
  // The pattern leaves a point and digits, so the text is a float of Python exactly when Number
  // reads it, which fails on a second point, as in 1.2.3.
  const value = Number(body.replace(/_/g, ""));
  return Number.isNaN(value) ? null : sign * value;
}

/**
 * Returns the type and the value of a plain scalar under the YAML 1.1 types of the type
 * repository, a timestamp, a merge key and a default value included.
 *
 * The value follows the base of the pattern: the octal `017` is 15 and the base-60 `10:00` is 600.
 * A form of the float pattern that names no number, such as `.` or `1.2.3`, reads as a string, as
 * PyYAML reads it. A timestamp has its text as value.
 */
export function repositoryReading(text: string): Yaml11Reading {
  return yaml11Reading(text, Y11_BOOL, Y11_FLOAT_BASE_10);
}

/**
 * Returns the type and the value of a plain scalar under the YAML 1.1 types of PyYAML, a timestamp,
 * a merge key and a default value included.
 *
 * PyYAML omits the booleans `y` and `n`, reads `_` between digits after the point, and reads a point
 * without a digit before it only without a sign and before a digit.
 */
export function pyyamlReading(text: string): Yaml11Reading {
  return yaml11Reading(text, PYYAML_BOOL, PYYAML_FLOAT_BASE_10);
}

/**
 * Returns the reading of a plain scalar under one source of the YAML 1.1 types, which differ in
 * their booleans and their floats of base 10; a float that names no number reads as a string.
 */
function yaml11Reading(text: string, booleans: RegExp, floats: RegExp): Yaml11Reading {
  if (Y11_NULL.test(text)) return { type: "null", value: null };
  if (booleans.test(text)) return { type: "bool", value: Y11_TRUE.has(text.toLowerCase()) };
  const integer = yaml11Int(text);
  if (integer !== null) return { type: "int", value: integer };
  if (
    floats.test(text) ||
    Y11_FLOAT_BASE_60.test(text) ||
    Y11_FLOAT_INF.test(text) ||
    Y11_FLOAT_NAN.test(text)
  ) {
    const value = yaml11Float(text);
    if (value !== null) return { type: "float", value };
  }
  if (Y11_TIMESTAMP.test(text)) return { type: "timestamp", value: text };
  if (text === "<<") return { type: "merge", value: text };
  if (text === "=") return { type: "value", value: text };
  return { type: "str", value: text };
}

/**
 * Whether a plain scalar reads as the same type and value under the core schema of YAML 1.2 and
 * under each source of the YAML 1.1 types, as the YAML scalars specification states.
 *
 * The two sources are the type repository and PyYAML, so `y` reads apart by the repository, and
 * `1.5_0` and `-.5` read apart by PyYAML. A day `YYYY-MM-DD`, and a moment `YYYY-MM-DDThh:mm:ss`
 * with a numeric offset `+hh:mm` or `-hh:mm` or none, read alike when they name a valid date, by the
 * exemption of the specification. Any other timestamp of YAML 1.1 reads apart.
 *
 * @param text The text of one plain scalar, as a file writes it without quotes.
 * @returns Whether a writer may write the string plain, as far as its type is concerned.
 */
export function readsAlike(text: string): boolean {
  return [repositoryReading(text), pyyamlReading(text)].every((reading) => same(reading, text));
}

/**
 * Whether the reading of one source of the YAML 1.1 types carries the data of the reading of the
 * core schema, under the exemption of a valid day and of a valid moment.
 */
function same(old: Yaml11Reading, text: string): boolean {
  const core = coreReading(text);
  if (old.type === "timestamp") return core.type === "str" && (isDate(text) || isMoment(text));
  if (old.type !== core.type) return false;
  if (typeof old.value === "number" && typeof core.value === "number") {
    if (Number.isNaN(old.value) && Number.isNaN(core.value)) return true;
  }
  return old.value === core.value;
}

/** How {@link scalar} writes a string. */
export interface ScalarOptions {
  /**
   * Whether the string may be written inside a flow collection, between brackets or braces: true
   * by default, which holds in every position. A writer of block collections only passes false, so
   * that a comma or a bracket does not quote the string.
   */
  readonly flow?: boolean;
}

/**
 * Whether the characters of a string meet the conditions of the specification on a plain string,
 * those of a flow collection included when `flow` holds.
 */
function plainForm(text: string, flow: boolean): boolean {
  const first = text.charAt(0);
  if (text === "" || first === " " || text.endsWith(" ")) return false;
  if (text.includes("\t") || UNQUOTABLE.test(text)) return false;
  if (INDICATORS.has(first) || text.startsWith("---") || text.startsWith("...")) return false;
  if (LEADING_INDICATORS.has(first) && (text.length === 1 || text.charAt(1) === " ")) return false;
  if (text.includes(": ") || text.includes(" #") || text.endsWith(":")) return false;
  return !flow || (first !== ":" && !FLOW_INDICATORS.test(text));
}

/**
 * Returns a string in double quotes, with the escapes of JSON and the escape `\u` of each character
 * that YAML cannot hold unescaped.
 */
function doubleQuoted(text: string): string {
  return JSON.stringify(text).replace(
    new RegExp(UNQUOTABLE.source, "gu"),
    (found) => `\\u${(found.codePointAt(0) ?? 0).toString(16).padStart(4, "0")}`,
  );
}

/**
 * Returns the written form of a string, as a key or a value of a YAML file.
 *
 * The string stays plain when the core schema reads it as a string, when {@link readsAlike} holds
 * for it, and when its characters meet the conditions of the specification on a plain string,
 * those of a flow collection included unless `flow` is false. Otherwise, it is written in single
 * quotes, or in double quotes with the escapes of JSON when it holds a line break, a byte order
 * mark or a character outside the printable set of YAML. For example, `lab` stays plain, `on` is
 * written `'on'`, and `a, b` is written `'a, b'`, or `a, b` with `flow` false.
 *
 * @param text The string to write.
 * @returns The text of the scalar, which every reader of YAML 1.1 or of the core schema reads as
 *   the string.
 */
export function scalar(text: string, { flow = true }: ScalarOptions = {}): string {
  if (coreReading(text).type === "str" && readsAlike(text) && plainForm(text, flow)) return text;
  if (!UNQUOTABLE.test(text)) return `'${text.replace(/'/g, "''")}'`;
  return doubleQuoted(text);
}
