/**
 * The records of a repository as targets: the identifier of each record and the units inside it.
 *
 * A record is a Markdown note, read through its frontmatter, a YAML or JSON document, or a TOML
 * document whose metadata source is `toml`. The schema of its contract may declare the field of
 * its identifier by `x-identifier`. Without that declaration, the identifier of a record is the key
 * `id` of the metadata source of the file, which the host selects from its configuration, as
 * {@link defaultIdentifier} reads it: by default the frontmatter of a note, and the top level of a
 * YAML or JSON document, then its block `metadata`.
 *
 * The units of a record are the items declared by `x-identifier` on the definition of the items of
 * an array, the objects declared by `x-identifier` on the definition of the value of a property,
 * then, in a note, the block anchors of its body. The units of one record share one namespace, so a
 * repeated identifier is kept twice, and the reading also keeps the place of each unit holding it, as
 * {@link DUPLICATE_UNIT}. A declared unit identifier outside the pattern `unit-id` is no unit, and
 * the reading keeps it apart.
 *
 * A field whose schema declares `x-units` names units of the same record. Each string of its value,
 * or of an array as its value, names a unit named by each declaration of the field; the
 * reading keeps apart each string that names none, as {@link UNKNOWN_UNIT_REFERENCE}. A value of
 * another type names no unit, and the validation of the record against its schema judges it.
 *
 * A field whose schema declares `x-own-field` names fields of the same record in the same way: each
 * string is a field path, and the reading keeps apart each string that names no field, as
 * {@link UNKNOWN_FIELD_REFERENCE}.
 *
 * The core schema of YAML 1.2 reads a plain key as a string unless the key writes a null, a
 * boolean or a number, such as `true` or `1`. A field path names a key by a string, so every walk
 * of the fields of the record would skip the value under such a key; the reading keeps apart each
 * such key, as {@link INVALID_KEY}, at the mapping holding it.
 */
import {
  blockAnchors,
  frontmatterProblem,
  isMapping,
  readDocument,
  splitFrontmatter,
  universalNewlines,
} from "./documents/text.js";
import { FieldPathError, matchNodes, parseFieldPath } from "./field-path.js";
import { pointer, valueAt, valuesAt, type KeyPath } from "./key-path.js";
import { builtInSource, defaultIdentifier, type MetadataSource } from "./metadata.js";
import type { NonStringKey } from "./documents/yaml.js";
import { matches } from "./resources.js";
import type { Declarations, UnitList, UnitReference } from "./schema/declarations.js";

/** The kind of problem of a value of a field declaring `x-units` that names no admitted unit. */
export const UNKNOWN_UNIT_REFERENCE = "unknown-unit-reference";

/** The kind of problem of a unit identifier held by two units of one record. */
export const DUPLICATE_UNIT = "duplicate-unit";

/** The kind of problem of a value of a field declaring `x-own-field` that names no field. */
export const UNKNOWN_FIELD_REFERENCE = "unknown-field-reference";

/** The kind of problem of a key of a mapping of a record that is not a string. */
export const INVALID_KEY = "invalid-key";

/** The format of the file of a record, read from its suffix. */
export type RecordFormat = "markdown" | "yaml" | "json" | "toml";

const SUFFIX_FORMATS: readonly (readonly [string, RecordFormat])[] = [
  [".md", "markdown"],
  [".yml", "yaml"],
  [".yaml", "yaml"],
  [".json", "json"],
  [".toml", "toml"],
];

/** Returns the format of the suffix of a file, `null` for a suffix that names no format. */
export function formatOf(path: string): RecordFormat | null {
  return SUFFIX_FORMATS.find(([suffix]) => path.endsWith(suffix))?.[1] ?? null;
}

/**
 * Parses the text of a TOML document, as the host supplies it; throws when the text does not
 * parse. The read side holds no TOML parser of its own.
 */
export type TomlParser = (text: string) => unknown;

/** How a record is parsed: its metadata source, and the TOML parser of the host. */
export interface ParseOptions {
  /** The metadata source of the file; its built-in source when absent. */
  readonly source?: MetadataSource | undefined;
  /** The TOML parser of the host; without it, a TOML record cannot be read. */
  readonly toml?: TomlParser | undefined;
}

/** The parsed text of a record, before its binding. */
export interface RecordSource {
  readonly path: string;
  readonly format: RecordFormat;
  /** The frontmatter of a note, or the top-level mapping of a document; empty when it holds none. */
  readonly data: Readonly<Record<string, unknown>>;
  /** The body of a note after its frontmatter; empty for a document. */
  readonly body: string;
  /** Each key of {@link RecordSource.data} that YAML reads as no string, in the order of the text. */
  readonly nonStringKeys: readonly NonStringKey[];
  /** The metadata source of the file, which gives its default identifier. */
  readonly metadata: MetadataSource;
  /** Why the record cannot be read; `null` when it can. */
  readonly problem: string | null;
}

/**
 * Parses the text of a record, `null` for a file that is no record: neither a Markdown note, nor a
 * YAML or JSON document, nor a TOML document whose metadata source is `toml`.
 */
export function parseRecord(
  path: string,
  raw: string,
  options: ParseOptions = {},
): RecordSource | null {
  const format = formatOf(path);
  const metadata = options.source ?? builtInSource(path);
  if (format === null || (format === "toml" && metadata.kind !== "toml")) return null;
  const text = universalNewlines(raw);
  const unreadable = (problem: string): RecordSource => ({
    path,
    format,
    data: {},
    nonStringKeys: [],
    body: "",
    metadata,
    problem,
  });
  if (format === "markdown") {
    const problem = frontmatterProblem(text);
    if (problem !== null) return unreadable(problem);
    const { data, nonStringKeys, body } = splitFrontmatter(text);
    return { path, format, data, nonStringKeys, body, metadata, problem: null };
  }
  let value: unknown;
  let nonStringKeys: readonly NonStringKey[] = [];
  if (format === "toml") {
    if (options.toml === undefined)
      return unreadable("the document cannot be parsed: the host supplies no TOML parser");
    try {
      value = options.toml(text);
    } catch (error) {
      const detail = error instanceof Error ? error.message : String(error);
      return unreadable(`the document cannot be parsed: ${detail || "no detail"}`);
    }
  } else {
    const reading = readDocument(path, text);
    if (!reading.ok)
      return unreadable(`the document cannot be parsed: ${reading.error || "no detail"}`);
    value = reading.value;
    nonStringKeys = reading.nonStringKeys;
  }
  const mapping = isMapping(value);
  return {
    path,
    format,
    data: isMapping(value) ? value : {},
    nonStringKeys: mapping ? nonStringKeys : [],
    body: "",
    metadata,
    problem: null,
  };
}

/** The identifier of a record, as its field holds it. */
export type IdentifierReading =
  | { readonly status: "valid"; readonly value: string; readonly pointer: string }
  /** The default field holds no value; the record declares no identifier, and no finding arises. */
  | { readonly status: "absent"; readonly pointer: string }
  /** The field declared by `x-identifier` holds no value. */
  | { readonly status: "missing"; readonly pointer: string }
  /** The field holds a value outside the pattern of `record-id`. */
  | { readonly status: "invalid"; readonly value: unknown; readonly pointer: string };

/** A value of a record that the check reports, at its JSON Pointer. */
export interface LocatedValue {
  readonly pointer: string;
  readonly value: unknown;
}

/**
 * A key of a mapping of a record that is not a string, which no field path names, reported at the
 * mapping holding it, as the function `key_issues` of the Python read side reports it.
 */
export interface InvalidKey {
  /** The JSON Pointer of the mapping holding the key. */
  readonly pointer: string;
  /** The key as the core schema of YAML 1.2 writes it, which tells two keys of one mapping apart. */
  readonly discriminator: string;
  /** Why the key is a problem, such as `the key true is a boolean, not a string, ...`. */
  readonly detail: string;
}

/** One record, read for its identifier, its contracts and its units. */
export interface RecordReading {
  readonly path: string;
  readonly format: RecordFormat;
  readonly data: Readonly<Record<string, unknown>>;
  /** The contract that the record follows, `null` when it names none. */
  readonly contract: string | null;
  /** The contracts of the record: its contract, then those its schema implements. */
  readonly contracts: readonly string[];
  /** The declarations of the schema of the record, `null` without a readable schema. */
  readonly declarations: Declarations | null;
  readonly identifier: IdentifierReading;
  /** Each later key path of the metadata source holding another identifier. */
  readonly conflicts: readonly LocatedValue[];
  readonly units: readonly string[];
  /** Each declared unit identifier outside the pattern `unit-id`. */
  readonly invalidUnits: readonly LocatedValue[];
  /**
   * Each declared unit identifier that another unit holds, then each identifier held only by block
   * anchors, once, whose pointer is empty.
   */
  readonly duplicateUnits: readonly LocatedValue[];
  /**
   * Each string of a field declaring `x-units` that names no unit named by one declaration of the
   * field, once, in the order of the declarations.
   */
  readonly unknownUnitReferences: readonly LocatedValue[];
  /** Each string of a field declaring `x-own-field` that names no field of the record. */
  readonly unknownFieldReferences: readonly LocatedValue[];
  /** Each key of a mapping of the record that is not a string, in the order of the document. */
  readonly invalidKeys: readonly InvalidKey[];
  /** Why the record cannot be read; `null` when it can. */
  readonly problem: string | null;
}

/** Reads a parsed record, bound to its contract and to the declarations of its schema. */
export function readRecord(
  source: RecordSource,
  contract: string | null,
  declarations: Declarations | null,
): RecordReading {
  const declared = declarations?.identifier ?? null;
  const readable = source.problem === null;
  const fallback = defaultIdentifier(source.metadata, source.data);
  const field = declared ?? fallback.keys;
  const at = pointer(...field);
  const value = !readable
    ? undefined
    : declared !== null
      ? valueAt(source.data, declared)
      : fallback.value;
  const identifier: IdentifierReading =
    value === undefined || value === null
      ? { status: declared === null ? "absent" : "missing", pointer: at }
      : matches("record-id", value)
        ? { status: "valid", value, pointer: at }
        : { status: "invalid", value, pointer: at };
  const conflicts =
    readable && declared === null
      ? fallback.conflicts.map((holder) => ({
          pointer: pointer(...holder.keys),
          value: holder.value,
        }))
      : [];
  const declaredUnits = new Map<string, string>();
  const invalidUnits: LocatedValue[] = [];
  for (const unit of declarations?.units ?? []) {
    for (const { keys, value: item } of valuesAt(source.data, unit.path)) {
      const name = valueAt(item, unit.identifier);
      if (name === undefined || name === null) continue;
      const place = pointer(...keys, ...unit.identifier);
      if (matches("unit-id", name)) declaredUnits.set(place, name);
      else invalidUnits.push({ pointer: place, value: name });
    }
  }
  const anchors = source.format === "markdown" && readable ? blockAnchors(source.body) : [];
  const units = [...declaredUnits.values(), ...anchors];
  return {
    path: source.path,
    format: source.format,
    data: source.data,
    contract,
    contracts: contract === null ? [] : [contract, ...(declarations?.implements ?? [])],
    declarations,
    identifier,
    conflicts,
    units: readable ? units : [],
    invalidUnits: readable ? invalidUnits : [],
    duplicateUnits: readable ? duplicates(declaredUnits, units) : [],
    unknownUnitReferences: readable ? unknownReferences(source.data, declarations) : [],
    unknownFieldReferences: readable
      ? (declarations?.ownFields ?? []).flatMap((path) =>
          strings(source.data, path).filter(({ value }) => !namesField(source.data, value)),
        )
      : [],
    invalidKeys: readable ? source.nonStringKeys.map(invalidKey) : [],
    problem: source.problem,
  };
}

/** Returns the problem of a key of a record that is not a string. */
function invalidKey(key: NonStringKey): InvalidKey {
  return {
    pointer: key.pointer,
    discriminator: key.written,
    detail: `the key ${key.written} is a ${key.type}, not a string, so no field path names it`,
  };
}

/**
 * Returns the place of each declared unit whose identifier two units hold, then each identifier
 * that only block anchors repeat, once, with an empty pointer.
 */
function duplicates(
  declared: ReadonlyMap<string, string>,
  units: readonly string[],
): LocatedValue[] {
  const repeated = new Set(units.filter((unit, index) => units.indexOf(unit) !== index));
  const held = new Set(declared.values());
  return [
    ...[...declared].map(([place, unit]) => ({ pointer: place, value: unit })),
    ...[...repeated]
      .filter((unit) => !held.has(unit))
      .map((unit) => ({ pointer: "", value: unit })),
  ].filter(({ value }) => repeated.has(value));
}

/** Whether a string is the field path of a field of a document; the root is no field. */
function namesField(data: unknown, value: string): boolean {
  try {
    const path = parseFieldPath(value);
    return path.length > 0 && matchNodes(path, data).length > 0;
  } catch (error) {
    if (error instanceof FieldPathError) return false;
    throw error;
  }
}

/** Returns each string of a field: its value, or each string of an array as its value. */
function strings(data: unknown, path: KeyPath): { pointer: string; value: string }[] {
  return valuesAt(data, path).flatMap(({ keys, value }) => {
    const named: [readonly (string | number)[], unknown][] = Array.isArray(value)
      ? value.map((item: unknown, index) => [[...keys, index], item])
      : [[keys, value]];
    return named.flatMap(([place, item]) =>
      typeof item === "string" ? [{ pointer: pointer(...place), value: item }] : [],
    );
  });
}

/**
 * Returns each string of a field declaring `x-units` that names no unit named by one of its
 * declarations, once: a string value, or a string item of an array value.
 */
function unknownReferences(
  data: Readonly<Record<string, unknown>>,
  declarations: Declarations | null,
): LocatedValue[] {
  const unknown = new Map<string, LocatedValue>();
  for (const reference of declarations?.references ?? []) {
    const admitted = unitsOf(data, reference);
    for (const named of strings(data, reference.path)) {
      if (!admitted.has(named.value) && !unknown.has(named.pointer)) {
        unknown.set(named.pointer, named);
      }
    }
  }
  return [...unknown.values()];
}

/** Returns the identifiers of the units that a declaration of `x-units` names. */
function unitsOf(data: unknown, reference: UnitReference): Set<string> {
  return new Set(reference.lists.flatMap((list) => identifiers(data, list)));
}

/**
 * Returns the identifier of each unit at each node that the field path of a list of units names:
 * each item of an array, or a single object; an identifier outside the pattern `unit-id` is no
 * unit.
 */
function identifiers(data: unknown, list: UnitList): string[] {
  return matchNodes(list.path, data)
    .flatMap(({ value }): unknown[] => {
      if (list.single) return [value];
      return Array.isArray(value) ? (value as unknown[]) : [];
    })
    .map((item) => valueAt(item, list.identifier))
    .filter((name): name is string => matches("unit-id", name));
}
