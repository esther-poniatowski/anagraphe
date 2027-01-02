/**
 * The reading of a YAML text by the core schema of YAML 1.2, as the YAML scalars specification
 * `docs/specification/yaml-scalars.md` requires of every reader of Anagraphe.
 *
 * The core schema resolves each plain scalar to a null, a boolean, an integer, a float or a string,
 * by the patterns of section 10.3.2 of YAML 1.2.2 below, which the Python read side applies too.
 * The schema holds no type of date, so a day and a moment read as strings, and no merge key, so a
 * plain `<<` reads as a string. An explicit tag of the core schema, such as `!!int`, admits only a
 * text of its pattern. The reading refuses an explicit tag outside the core schema, such as `!!set`
 * or `!!timestamp`, and the name of an anchor or an alias that PyYAML reads apart, as in `&a:`.
 */
import { isAlias, parseDocument, visit, type Document, type ScalarTag, type Tags } from "yaml";

// The plain scalars of the core schema, section 10.3.2 of YAML 1.2.2. Without the flag `m`, `$`
// admits the end of the text alone, as `\Z` of Python does.
const CORE_NULL = /^(?:null|Null|NULL|~|)$/;
const CORE_BOOL = /^(?:true|True|TRUE|false|False|FALSE)$/;
const CORE_INT = /^(?:[-+]?[0-9]+|0o[0-7]+|0x[0-9a-fA-F]+)$/;
const CORE_FLOAT =
  /^(?:[-+]?(?:\.[0-9]+|[0-9]+(?:\.[0-9]*)?)(?:[eE][-+]?[0-9]+)?|[-+]?\.(?:inf|Inf|INF)|\.(?:nan|NaN|NAN))$/;

/** The type and the value of a plain scalar under the core schema of YAML 1.2. */
export type CoreReading =
  | { readonly type: "null"; readonly value: null }
  | { readonly type: "bool"; readonly value: boolean }
  | { readonly type: "int"; readonly value: bigint }
  | { readonly type: "float"; readonly value: number }
  | { readonly type: "str"; readonly value: string };

/** Returns the value of an integer of the core schema, `0o17` and `0x1F` included. */
function coreInt(text: string): bigint {
  // BigInt reads a signed decimal integer, and the prefixes 0o and 0x, as the core schema does.
  return BigInt(text);
}

/** Returns the value of a float of the core schema. */
function coreFloat(text: string): number {
  const lowered = text.toLowerCase();
  if (lowered.endsWith(".inf")) return text.startsWith("-") ? -Infinity : Infinity;
  if (lowered === ".nan") return NaN;
  return Number(text);
}

/**
 * Returns the type and the value of a plain scalar under the core schema of YAML 1.2; an integer
 * as a `bigint`, so that its value stays exact.
 */
export function coreReading(text: string): CoreReading {
  if (CORE_NULL.test(text)) return { type: "null", value: null };
  if (CORE_BOOL.test(text)) return { type: "bool", value: text.toLowerCase() === "true" };
  if (CORE_INT.test(text)) return { type: "int", value: coreInt(text) };
  if (CORE_FLOAT.test(text)) return { type: "float", value: coreFloat(text) };
  return { type: "str", value: text };
}

/**
 * The tags of one type of the core schema: the implicit tag, which resolves a plain scalar of its
 * pattern, then the explicit tag, which refuses a text outside the pattern. The package `yaml`
 * selects the explicit tag for a scalar that names the tag.
 */
function coreTags(
  type: string,
  name: string,
  pattern: RegExp,
  construct: (text: string) => unknown,
): ScalarTag[] {
  const tag = `tag:yaml.org,2002:${type}`;
  return [
    { tag, default: true, test: pattern, resolve: construct },
    {
      tag,
      resolve: (text, onError) => {
        if (pattern.test(text)) return construct(text);
        onError(`${JSON.stringify(text)} is no ${name} of the core schema of YAML 1.2`);
        return text;
      },
    },
  ];
}

/** The scalar tags of the reading: the four types of the core schema. */
const CORE_SCALARS: readonly ScalarTag[] = [
  ...coreTags("null", "null", CORE_NULL, () => null),
  ...coreTags("bool", "boolean", CORE_BOOL, (text) => text.toLowerCase() === "true"),
  ...coreTags("int", "integer", CORE_INT, coreInt),
  ...coreTags("float", "float", CORE_FLOAT, coreFloat),
];

/** The prefix of the tags of YAML, which a file writes `!!`. */
const YAML_TAG_PREFIX = "tag:yaml.org,2002:";

/**
 * The explicit tags that the reading admits: the seven tags of the core schema, and the
 * non-specific tag `!`, which names a string.
 */
const CORE_TAGS = new Set([
  ...["null", "bool", "int", "float", "str", "seq", "map"].map((name) => YAML_TAG_PREFIX + name),
  "!",
]);

/** The name of an anchor or an alias that PyYAML and the grammar of YAML 1.2 read alike. */
const PORTABLE_NAME = /^[0-9A-Za-z_-]+$/;

/**
 * Returns the reason to refuse a parsed document, undefined when none: the first explicit tag
 * outside the core schema, or the first name of an anchor or an alias outside
 * {@link PORTABLE_NAME}, in the order of the document.
 */
function refusal(document: Document): string | undefined {
  let reason: string | undefined;
  visit(document, {
    Node(_key, node) {
      if (isAlias(node)) {
        if (!PORTABLE_NAME.test(node.source))
          reason = `the alias name ${node.source} is not portable`;
      } else if (node.tag !== undefined && !CORE_TAGS.has(node.tag)) {
        const shown = node.tag.startsWith(YAML_TAG_PREFIX)
          ? `!!${node.tag.slice(YAML_TAG_PREFIX.length)}`
          : node.tag;
        reason = `the tag ${shown} lies outside the core schema of YAML 1.2`;
      } else if (node.anchor !== undefined && !PORTABLE_NAME.test(node.anchor)) {
        reason = `the anchor name ${node.anchor} is not portable`;
      }
      return reason === undefined ? undefined : visit.BREAK;
    },
  });
  return reason;
}

/**
 * The tags of the core schema of the package `yaml` kept beside {@link CORE_SCALARS}: the
 * collections and the strings. The package resolves the other explicit tags of YAML, such as
 * `!!binary` or `!!set`, among its known tags.
 */
const KEPT = new Set(["map", "seq", "str"].map((name) => `tag:yaml.org,2002:${name}`));

/** How a reading returns its integers. */
export interface YamlOptions {
  /**
   * An integer as a `number`, by default, or as a `bigint`, so that a caller tells the integer
   * `1` from the float `1.0`, as Python does.
   */
  readonly integers?: "number" | "bigint";
}

/** A key of a mapping that the core schema reads as no string. */
export interface NonStringKey {
  /** The JSON Pointer of the mapping holding the key. */
  readonly pointer: string;
  /** The key as the core schema writes it, such as `true`, `1` or `1.5`. */
  readonly written: string;
  /** The type of the key. */
  readonly type: "null" | "boolean" | "integer" | "float";
}

/** The outcome of reading a YAML text. */
export type YamlReading =
  | {
      readonly ok: true;
      readonly value: unknown;
      /**
       * Each key that the core schema reads as no string, such as `2024:` or `true:`, in the order
       * of the document: the keys of a mapping, then those of its values. Each key is converted to
       * the string that Python writes for it.
       */
      readonly nonStringKeys: readonly NonStringKey[];
    }
  | { readonly ok: false; readonly error: string };

/** Raised for a key that is a mapping or a sequence, which PyYAML refuses as unhashable. */
class UnhashableKey extends Error {}

/**
 * Returns a float as `repr` of Python writes it: the shortest digits, in positional notation with
 * a point for an exponent from -4 to 15, and in scientific notation with a signed exponent of at
 * least two digits otherwise.
 */
function pythonFloat(value: number): string {
  if (Number.isNaN(value)) return "nan";
  if (!Number.isFinite(value)) return value > 0 ? "inf" : "-inf";
  if (value === 0) return Object.is(value, -0) ? "-0.0" : "0.0";
  const [mantissa = "", power = "0"] = value.toExponential().split("e");
  const exponent = Number(power);
  const digits = mantissa.replace("-", "").replace(".", "");
  const sign = value < 0 ? "-" : "";
  if (exponent < -4 || exponent >= 16) {
    const body = digits.length > 1 ? `${digits[0]}.${digits.slice(1)}` : digits;
    const magnitude = String(Math.abs(exponent)).padStart(2, "0");
    return `${sign}${body}e${exponent < 0 ? "-" : "+"}${magnitude}`;
  }
  if (exponent < 0) return `${sign}0.${"0".repeat(-exponent - 1)}${digits}`;
  const whole = digits.slice(0, exponent + 1).padEnd(exponent + 1, "0");
  return `${sign}${whole}.${digits.slice(exponent + 1) || "0"}`;
}

/** Returns the string that Python writes for a scalar key of a mapping, `str` of the key. */
function pythonKey(key: unknown): string {
  if (key === true) return "True";
  if (key === false) return "False";
  if (key === null || key === undefined) return "None";
  if (typeof key === "string" || typeof key === "bigint") return String(key);
  if (typeof key === "number") return pythonFloat(key);
  throw new UnhashableKey("found unhashable key");
}

/** Returns a key that is no string as the core schema writes it, with its type. */
function nonStringKey(key: unknown, at: string): NonStringKey {
  if (key === null || key === undefined) return { pointer: at, written: "null", type: "null" };
  if (typeof key === "boolean") return { pointer: at, written: String(key), type: "boolean" };
  if (typeof key === "bigint") return { pointer: at, written: String(key), type: "integer" };
  if (typeof key === "number") return { pointer: at, written: pythonFloat(key), type: "float" };
  throw new UnhashableKey("found unhashable key");
}

/** Escapes a key as a token of a JSON Pointer. */
function token(key: string): string {
  return key.replace(/~/g, "~0").replace(/\//g, "~1");
}

/**
 * Converts the maps of a value into objects and its integers as `options` asks, recording each
 * key that is no string, the keys of a mapping before those of its values.
 */
function plain(
  value: unknown,
  at: string,
  nonStringKeys: NonStringKey[],
  options: YamlOptions,
): unknown {
  if (value instanceof Map) {
    const entries: [string, unknown][] = [];
    for (const [key, item] of value as Map<unknown, unknown>) {
      if (typeof key !== "string") nonStringKeys.push(nonStringKey(key, at));
      entries.push([pythonKey(key), item]);
    }
    const object: Record<string, unknown> = {};
    for (const [name, item] of entries) {
      // A key such as __proto__ stays an own key, as in a Python mapping.
      Object.defineProperty(object, name, {
        value: plain(item, `${at}/${token(name)}`, nonStringKeys, options),
        enumerable: true,
        writable: true,
        configurable: true,
      });
    }
    return object;
  }
  if (Array.isArray(value)) {
    return value.map((item: unknown, index) =>
      plain(item, `${at}/${index}`, nonStringKeys, options),
    );
  }
  if (typeof value === "bigint" && options.integers !== "bigint") return Number(value);
  return value;
}

/**
 * Reads a YAML text by the core schema of YAML 1.2, as the Python read side reads it: an empty
 * text reads as `null`, a text holding several documents fails, and of two equal keys the last
 * value is kept. A text fails too when it holds an explicit tag outside the core schema, or the
 * name of an anchor or an alias with a character other than a letter, a digit, `-` or `_`.
 */
export function readYaml(text: string, options: YamlOptions = {}): YamlReading {
  const document = parseDocument(text, {
    version: "1.2",
    schema: "core",
    uniqueKeys: false,
    customTags: (tags: Tags): Tags => [
      // The base tags of the core schema are objects; a name would select a tag by name.
      ...tags.filter((tag) => typeof tag !== "string" && KEPT.has(tag.tag)),
      ...CORE_SCALARS,
    ],
  });
  const [error] = document.errors;
  if (error !== undefined) return { ok: false, error: error.message.split("\n")[0] ?? "" };
  const refused = refusal(document);
  if (refused !== undefined) return { ok: false, error: refused };
  const nonStringKeys: NonStringKey[] = [];
  try {
    const value = plain(document.toJS({ mapAsMap: true }), "", nonStringKeys, options);
    return { ok: true, value, nonStringKeys };
  } catch (error) {
    // The package yaml raises a ReferenceError for an alias without anchor, where PyYAML raises.
    if (error instanceof UnhashableKey || error instanceof ReferenceError) {
      return { ok: false, error: error.message };
    }
    throw error;
  }
}
