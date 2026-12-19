/**
 * The declarations that the schema of a contract makes for the logical targets, read from the
 * nodes of its walk:
 *
 * - `x-identifier` on a node of the root, reached through `allOf` and `$ref`, names the field
 *   holding the identifier of the record, as a dotted path of property names; the first
 *   declaration in the order of the walk applies;
 * - `x-identifier` on a definition reached as the items of an array names the field holding the
 *   identifier of each item, and makes each item a unit of the record;
 * - `x-identifier` on a definition reached as the value of a property names the field holding the
 *   identifier of that object, and makes the object a single unit of the record;
 * - a `$ref` equal to the URI of the definition `target` makes its value a target field, and
 *   `x-target-contract` on a node of the same key path lists the contracts that its record must
 *   satisfy;
 * - `x-implements` on a node of the root names the contracts that the records also implement;
 * - `x-units` on a node lists the field paths, from the root of the record, of the units that its
 *   values name: each path names an array whose items `x-identifier` declares as units, or an
 *   object that `x-identifier` declares as a single unit. The wildcard `[*]` of a path steps into
 *   every item of an array, so that one path names the arrays nested in the items of another;
 * - `x-own-field: true` on a node makes each of its values the field path of a field of the same
 *   record.
 *
 * A node reached through `anyOf` or `oneOf` describes only the values matching its branch, so its
 * `x-identifier` is not read, and a value of its target field is a target only when it is a
 * mapping.
 */
import {
  ANY_KEY,
  FieldPathError,
  parseFieldPathPattern,
  type PatternSegment,
} from "../field-path.js";
import { pathKey, pointer, properties, type KeyPath, type Step } from "../key-path.js";
import type { LoadedSchema } from "../ports.js";
import { ADDRESSING_ID, PROPERTY_PATH, TARGET_REFERENCE } from "../resources.js";
import { readContracts } from "../target.js";
import { record, walkSchema, type SchemaNode, type SchemaProblem } from "./walk.js";

/** The keyword naming the field of an identifier. */
export const IDENTIFIER = "x-identifier";
/** The keyword typing a target field by the contracts of its record. */
export const TARGET_CONTRACT = "x-target-contract";
/** The keyword naming the contracts that a root schema implements. */
export const IMPLEMENTS = "x-implements";
/** The keyword naming the arrays of units of the same record that the values of a field name. */
export const UNITS = "x-units";
/** The keyword declaring that the values of a field name fields of the same record. */
export const OWN_FIELD = "x-own-field";
/** The kind of problem of an invalid `x-identifier`. */
export const INVALID_IDENTIFIER_DECLARATION = "invalid-identifier-declaration";
/** The kind of problem of an invalid `x-target-contract`. */
export const INVALID_TARGET_CONTRACT = "invalid-target-contract";
/** The kind of problem of an invalid `x-units`. */
export const INVALID_UNITS_DECLARATION = "invalid-units-declaration";
/** The kind of problem of an `x-own-field` holding a value other than `true`. */
export const INVALID_OWN_FIELD_DECLARATION = "invalid-own-field-declaration";

/** A field of a record whose values are logical targets. */
export interface TargetField {
  readonly path: KeyPath;
  /**
   * Whether every node reaching the definition does so through `anyOf` or `oneOf`, so that a value
   * is a target only when it is a mapping.
   */
  readonly conditional: boolean;
  /** The valid declarations of `x-target-contract` at the key path of the field. */
  readonly contracts: readonly (readonly string[])[];
}

/**
 * The items of an array of a record that form its units, or an object of a record that forms a
 * single unit, with the field of their identifier.
 */
export interface UnitDeclaration {
  /**
   * The key path of the units: its last step names every item of an array, or the property holding
   * a single object.
   */
  readonly path: KeyPath;
  readonly identifier: readonly string[];
}

/**
 * The units of a record named by an entry of `x-units`: the items of an array, or a single object,
 * in each place that the wildcards of the entry reach.
 */
export interface UnitList {
  /** The entry as written, a field path from the root of the record, with or without `[*]`. */
  readonly text: string;
  readonly path: readonly PatternSegment[];
  /** The field of the identifier of each unit, from its declaration of units. */
  readonly identifier: readonly string[];
  /** Whether the entry names a single object, rather than an array whose items are units. */
  readonly single: boolean;
}

/**
 * A field of a record whose values name units of the same record, among the units named by one
 * declaration of `x-units`.
 */
export interface UnitReference {
  readonly path: KeyPath;
  readonly lists: readonly UnitList[];
}

/** What the schema of one contract declares for the targets. */
export interface Declarations {
  /** The field of the identifier of a record; `null` when the default applies. */
  readonly identifier: readonly string[] | null;
  readonly units: readonly UnitDeclaration[];
  readonly targets: readonly TargetField[];
  /** The contracts named by `x-implements` at the root. */
  readonly implements: readonly string[];
  /**
   * The fields declaring `x-units`, one entry per valid declaration; a value of the field names a
   * unit named by each of its declarations.
   */
  readonly references: readonly UnitReference[];
  /** The key path of each field declaring `x-own-field`, whose values name fields of the record. */
  readonly ownFields: readonly KeyPath[];
  /** The invalid declarations and the unresolved references met, each once. */
  readonly problems: readonly SchemaProblem[];
}

/** Reads the declarations of a schema from the nodes of its walk. */
export function readDeclarations(schema: LoadedSchema): Declarations {
  const problems: SchemaProblem[] = [];
  const nodes = walkSchema(schema, new Set([ADDRESSING_ID]), problems).filter(
    (node): node is SchemaNode & { readonly path: KeyPath } => node.path !== null,
  );
  const paths = new Set(nodes.map((node) => pathKey(node.path)));
  let identifier: readonly string[] | null = null;
  const units = new Map<string, UnitDeclaration>();
  const targets = new Map<string, { path: KeyPath; conditional: boolean }>();
  const contracts = new Map<string, (readonly string[])[]>();
  const implemented = new Set<string>();
  const referencing: (SchemaNode & { readonly path: KeyPath })[] = [];
  const ownFields = new Map<string, KeyPath>();
  for (const node of nodes) {
    const { value, path } = node;
    const last = path[path.length - 1];
    if (
      IDENTIFIER in value &&
      !node.conditional &&
      (last === undefined || last.kind === "items" || last.kind === "property")
    ) {
      const segments = identifierField(node, paths, problems);
      if (segments !== null && last === undefined) identifier ??= segments;
      else if (segments !== null) {
        units.set(pathKey(path) + JSON.stringify(segments), { path, identifier: segments });
      }
    }
    if (TARGET_CONTRACT in value) {
      const reading = readContracts(value[TARGET_CONTRACT]);
      if (!reading.ok) {
        problem(problems, INVALID_TARGET_CONTRACT, node, TARGET_CONTRACT, reading.detail);
      } else {
        const known = contracts.get(pathKey(path)) ?? [];
        const entries = reading.entries;
        if (!known.some((other) => other.join("\n") === entries.join("\n"))) known.push(entries);
        contracts.set(pathKey(path), known);
      }
    }
    if (value["$ref"] === TARGET_REFERENCE) {
      const previous = targets.get(pathKey(path));
      targets.set(pathKey(path), {
        path,
        conditional: (previous?.conditional ?? true) && node.conditional,
      });
    }
    if (IMPLEMENTS in value && last === undefined && !node.conditional) {
      for (const name of names(value[IMPLEMENTS])) implemented.add(name);
    }
    if (UNITS in value) referencing.push(node);
    if (OWN_FIELD in value) {
      if (value[OWN_FIELD] === true) ownFields.set(pathKey(path), path);
      else {
        const written = JSON.stringify(value[OWN_FIELD]);
        const detail = `${OWN_FIELD} must be true, not ${written}`;
        problem(problems, INVALID_OWN_FIELD_DECLARATION, node, OWN_FIELD, detail);
      }
    }
  }
  const declared = new Map(
    [...units.values()].map((unit) => [pathKey(unit.path), unit.identifier] as const),
  );
  const references = new Map<string, UnitReference>();
  for (const node of referencing) {
    const lists = unitLists(node, declared, problems);
    if (lists === null) continue;
    const key = JSON.stringify([pathKey(node.path), lists.map((list) => list.text)]);
    if (!references.has(key)) references.set(key, { path: node.path, lists });
  }
  return {
    identifier,
    units: [...units.values()],
    targets: [...targets.entries()].map(([key, field]) => ({
      ...field,
      contracts: contracts.get(key) ?? [],
    })),
    implements: [...implemented],
    references: [...references.values()],
    ownFields: [...ownFields.values()],
    problems,
  };
}

/** Records an invalid declaration at a keyword of a node, once. */
function problem(
  problems: SchemaProblem[],
  kind: string,
  node: SchemaNode,
  keyword: string,
  detail: string,
): void {
  record(problems, { kind, document: node.document, pointer: node.at + pointer(keyword), detail });
}

/**
 * Returns the field named by the `x-identifier` of a node, `null` after recording why the
 * declaration is invalid: it is not a dotted path of property names, or names no property that the
 * walk reached.
 */
function identifierField(
  node: SchemaNode & { readonly path: KeyPath },
  paths: ReadonlySet<string>,
  problems: SchemaProblem[],
): readonly string[] | null {
  const value = node.value[IDENTIFIER];
  if (typeof value !== "string" || !PROPERTY_PATH.test(value)) {
    const written = JSON.stringify(value) ?? String(value);
    problem(
      problems,
      INVALID_IDENTIFIER_DECLARATION,
      node,
      IDENTIFIER,
      `${IDENTIFIER} ${written} is not a dotted path of property names, such as about.id`,
    );
    return null;
  }
  const segments = value.split(".");
  if (!paths.has(pathKey([...node.path, ...properties(segments)]))) {
    problem(
      problems,
      INVALID_IDENTIFIER_DECLARATION,
      node,
      IDENTIFIER,
      `${IDENTIFIER} ${value} names no property of its schema`,
    );
    return null;
  }
  return segments;
}

/**
 * Returns the units named by the `x-units` of a node, `null` after recording why the declaration is
 * invalid: it is no non-empty list, an entry is no field path, or an entry names neither an array
 * whose items declare `x-identifier` nor an object that declares it. A key of a field path steps
 * into a property, and a position or the wildcard `[*]` into the items of an array; only a path
 * whose last segment is a key names a single object. The wildcard `*` is invalid, since the values
 * of a mapping under undeclared keys are no units.
 *
 * @param declared The field of the identifier of each declaration of units, by the key of its key
 *   path: the key path of the items of an array, or of a single object.
 */
function unitLists(
  node: SchemaNode & { readonly path: KeyPath },
  declared: ReadonlyMap<string, readonly string[]>,
  problems: SchemaProblem[],
): UnitList[] | null {
  const value = node.value[UNITS];
  const invalid = (detail: string): null => {
    problem(problems, INVALID_UNITS_DECLARATION, node, UNITS, detail);
    return null;
  };
  if (!Array.isArray(value) || value.length === 0) {
    const written = JSON.stringify(value) ?? String(value);
    return invalid(`${UNITS} must be a non-empty list of field paths, not ${written}`);
  }
  const lists: UnitList[] = [];
  for (const entry of value as unknown[]) {
    const written = JSON.stringify(entry) ?? String(entry);
    if (typeof entry !== "string") return invalid(`${UNITS} entry ${written} is not a field path`);
    let path: PatternSegment[];
    try {
      path = parseFieldPathPattern(entry);
    } catch (error) {
      if (!(error instanceof FieldPathError)) throw error;
      return invalid(`${UNITS} entry ${written}: ${error.message}`);
    }
    if (path.includes(ANY_KEY)) {
      return invalid(`${UNITS} entry ${written} holds the wildcard *, and admits only [*]`);
    }
    const steps: Step[] = path.map((segment) =>
      typeof segment === "string"
        ? { kind: "property", name: segment }
        : { kind: "items", start: 0 },
    );
    let identifier = declared.get(pathKey([...steps, { kind: "items", start: 0 }]));
    const single = identifier === undefined && typeof path[path.length - 1] === "string";
    if (single) identifier = declared.get(pathKey(steps));
    if (identifier === undefined) {
      return invalid(
        `${UNITS} entry ${entry} names neither an array of the record whose items declare ` +
          `${IDENTIFIER} nor an object that declares it`,
      );
    }
    lists.push({ text: entry, path, identifier, single });
  }
  return lists;
}

/** Returns the contracts named by `x-implements`: a string, or a list of strings. */
function names(value: unknown): string[] {
  const items: unknown[] = typeof value === "string" ? [value] : Array.isArray(value) ? value : [];
  return items.filter((item): item is string => typeof item === "string");
}
