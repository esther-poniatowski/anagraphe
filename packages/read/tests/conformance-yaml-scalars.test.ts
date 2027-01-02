/**
 * The conformance cases of `specs/conformance/yaml-scalars.yml`: the readings of each class of plain
 * scalars under YAML 1.1 and under the core schema of YAML 1.2, the result of `readsAlike`, the
 * written form of the text as a string, and the written form of a string under each condition of
 * the specification on its characters. The tests also show that the reading of a text follows the
 * core schema on each case, and that the flow form of a target reads back as its mapping.
 */
import { describe, expect, it } from "vitest";
import { coreReading, readYaml } from "../src/documents/yaml.js";
import {
  pyyamlReading,
  readsAlike,
  repositoryReading,
  scalar,
} from "../src/documents/yaml-scalars.js";
import { formatTarget } from "../src/target.js";
import { suite } from "./support/conformance.js";

const SUITE = suite("yaml-scalars.yml");

/** A reading of a case: a type, and the value of that type. */
interface CaseReading {
  readonly type: string;
  readonly value: unknown;
}

interface ScalarCase {
  readonly id: string;
  readonly row?: string;
  readonly text: string;
  readonly repository: CaseReading;
  readonly pyyaml: CaseReading;
  readonly core: CaseReading;
  readonly alike: boolean;
  readonly written: string;
}

/** A case of a condition on the characters of a plain string. */
interface PlainCase {
  readonly id: string;
  readonly condition: string;
  readonly text: string;
  readonly flow: string;
  readonly block: string;
}

const APART = SUITE["apart"] as ScalarCase[];
const ALIKE = SUITE["alike"] as ScalarCase[];
const PLAIN = SUITE["plain"] as PlainCase[];
const CASES = [...APART, ...ALIKE];

/** The rows of the table of the specification, each with at least one case. */
const ROWS = [
  "boolean",
  "base-60",
  "leading-zero",
  "octal-prefix",
  "binary-or-separator",
  "exponent-without-point",
  "sign-before-the-point",
  "merge-or-value",
  "day-or-moment",
];

/** The conditions of the specification on the characters of a plain string, each with a case. */
const CONDITIONS = [
  "not-empty-nor-spaced",
  "printable-characters",
  "no-line-break",
  "opening-indicator",
  "leading-indicator",
  "colon-or-hash",
  "flow-collection",
];

/** The plain forms that the specification names as reading alike, each with a case. */
const FORMS_READING_ALIKE = [
  "hexadecimal",
  "infinity",
  "not-a-number",
  "boolean-true",
  "boolean-false",
  "integer",
  "float",
  "day",
  "moment-with-an-offset",
  "lone-point",
  "several-points",
];

/** The type of a key that is no string, as the reading names it, for each type of the core schema. */
const KEY_TYPES: Readonly<Record<string, string>> = {
  null: "null",
  bool: "boolean",
  int: "integer",
  float: "float",
};

/** Returns the expected value of a reading, an integer as a `bigint`. */
function expectedValue(reading: CaseReading): unknown {
  return reading.type === "int" ? BigInt(reading.value as number) : reading.value;
}

describe("the suite of the YAML scalars", () => {
  it("has a case for every row of the table and every form reading alike", () => {
    expect([...new Set(APART.map((check) => check.row))].sort()).toEqual([...ROWS].sort());
    const ids = ALIKE.map((check) => check.id);
    expect(FORMS_READING_ALIKE.filter((id) => !ids.includes(id))).toEqual([]);
    expect(APART.every((check) => !check.alike)).toBe(true);
    expect(ALIKE.every((check) => check.alike)).toBe(true);
    expect([...new Set(PLAIN.map((check) => check.condition))].sort()).toEqual(
      [...CONDITIONS].sort(),
    );
  });
});

describe.each(CASES)("the case $id", (check) => {
  it("reads alike exactly when the case states it", () => {
    expect(readsAlike(check.text)).toBe(check.alike);
  });

  it("states the reading of each source of YAML 1.1 and of the core schema", () => {
    expect(repositoryReading(check.text)).toEqual({
      type: check.repository.type,
      value: expectedValue(check.repository),
    });
    expect(pyyamlReading(check.text)).toEqual({
      type: check.pyyaml.type,
      value: expectedValue(check.pyyaml),
    });
    expect(coreReading(check.text)).toEqual({
      type: check.core.type,
      value: expectedValue(check.core),
    });
  });

  it("is written in the form of the case, which reads back as the text", () => {
    expect(scalar(check.text)).toBe(check.written);
    const reading = readYaml(`v: ${check.written}\n`);
    expect(reading.ok && reading.value).toEqual({ v: check.text });
  });

  it("is read by the core schema, as a value and as a key", () => {
    const reading = readYaml(`v: ${check.text}\n`, { integers: "bigint" });
    expect(reading.ok && reading.value).toEqual({
      v: expectedValue(check.core),
    });
    const key = readYaml(`${check.text}: v\n`);
    expect(key.ok && key.nonStringKeys.map(({ type }) => type)).toEqual(
      check.core.type === "str" ? [] : [KEY_TYPES[check.core.type]],
    );
  });
});

describe.each(PLAIN)("the condition case $id", (check) => {
  it("is written in the forms of the case, which read back as the text", () => {
    expect(scalar(check.text)).toBe(check.flow);
    expect(scalar(check.text, { flow: false })).toBe(check.block);
    const flow = readYaml(`[${check.flow}]`);
    expect(flow.ok && flow.value).toEqual([check.text]);
    const block = readYaml(`- ${check.block}\n`);
    expect(block.ok && block.value).toEqual([check.text]);
  });
});

describe("the written form of a string", () => {
  it("leaves plain outside a flow collection a string that only a flow collection reads apart", () => {
    expect(scalar("a, b")).toBe("'a, b'");
    expect(scalar("a, b", { flow: false })).toBe("a, b");
    expect(scalar("[x]", { flow: false })).toBe("'[x]'");
    expect(scalar("on", { flow: false })).toBe("'on'");
  });

  it("reads back in every context, and stays plain only when it reads alike", () => {
    const alphabet = [..."ab01 :#-'\"\\,[]{}?!&*|>%@`.\t\n\r_eExo+~"];
    alphabet.push("\x85", "\u2028", "\ufeff", "\x00", "\x7f", "\u00e9", "\u{1f600}");
    // A linear congruential generator, so that every run writes the same texts.
    let seed = 20270101;
    const next = (bound: number): number => {
      seed = (seed * 1103515245 + 12345) % 2 ** 31;
      return seed % bound;
    };
    for (let count = 0; count < 2000; count += 1) {
      const text = Array.from({ length: next(7) }, () => alphabet[next(alphabet.length)]).join("");
      const written = scalar(text);
      if (written === text) expect(readsAlike(text)).toBe(true);
      const contexts: [string, unknown][] = [
        [written, text],
        [`${written}: v`, { [text]: "v" }],
        [`[${written}]`, [text]],
        [`{k: ${written}}`, { k: text }],
      ];
      for (const [source, expected] of contexts) {
        const reading = readYaml(source);
        expect(reading.ok && reading.value, JSON.stringify([text, written])).toEqual(expected);
      }
    }
  });
});

describe.each(["no", "on", "y", "2024", "1e5", "0o17"])("a target naming %s", (identifier) => {
  it("reads back as its mapping", () => {
    const written = formatTarget({ repository: "lab", id: identifier });
    const reading = readYaml(written);
    expect(reading.ok && reading.value).toEqual({
      repository: "lab",
      id: identifier,
    });
  });
});
