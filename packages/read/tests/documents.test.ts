/**
 * The texts of the files as the Python read side reads them: the scalars of the core schema of YAML
 * 1.2, the keys of a mapping, the frontmatter of a note and its block anchors.
 */
import { describe, expect, it } from "vitest";
import {
  blockAnchors,
  frontmatterProblem,
  readDocument,
  splitFrontmatter,
  universalNewlines,
} from "../src/documents/text.js";
import { readYaml } from "../src/documents/yaml.js";

/** Returns the value of a reading that must succeed. */
function value(text: string, options: Parameters<typeof readYaml>[1] = {}): unknown {
  const reading = readYaml(text, options);
  if (!reading.ok) throw new Error(reading.error);
  return reading.value;
}

describe("the scalars of a YAML text", () => {
  it.each([
    ["y", "y"],
    ["n", "n"],
    ["yes", "yes"],
    ["Off", "Off"],
    ["09", 9],
    ["017", 17],
    ["0o17", 15],
    ["1_000", "1_000"],
    ["0x1F", 31],
    ["0b101", "0b101"],
    ["-1:30", "-1:30"],
    ["1e3", 1000],
    ["1.5e+3", 1500],
    ["1.", 1],
    [".inf", Infinity],
    ["~", null],
    ["Null", null],
    ["=", "="],
    ["study.a", "study.a"],
  ])("read %s by the core schema of YAML 1.2", (text, expected) => {
    expect(value(`v: ${text}\n`)).toEqual({ v: expected });
  });

  it("reads a day, a moment and an impossible day as strings", () => {
    expect(value("a: 2026-11-20\nb: 2026-11-20 10:00:00\nc: 2026-02-30\n")).toEqual({
      a: "2026-11-20",
      b: "2026-11-20 10:00:00",
      c: "2026-02-30",
    });
  });

  it.each([
    "k: !!set {a, b}",
    "k: !!omap [a: 1]",
    "k: !!binary aGk=",
    "k: !!timestamp 2026-12-01",
    "base: &b {x: 1}\nm:\n  !!merge <<: *b",
    "k: !note x",
  ])("fails on %s, an explicit tag outside the core schema", (text) => {
    const reading = readYaml(text);
    expect(reading.ok ? null : reading.error).toMatch(/outside the core schema/);
  });

  it.each(["&a: v\n", "- &a: v\n", "k: &a@b x\n"])(
    "fails on %s, the name of an anchor that PyYAML reads apart",
    (text) => {
      const reading = readYaml(text);
      expect(reading.ok ? null : reading.error).toMatch(/name .* is not portable/);
    },
  );

  it("reads the non-specific tag as a string, and a portable anchor as its node", () => {
    expect(value("k: ! 12\n")).toEqual({ k: "12" });
    expect(value("a: &b-1_c {x: 1}\nd: [*b-1_c]\n")).toEqual({ a: { x: 1 }, d: [{ x: 1 }] });
  });

  it.each(["!!int abc", "!!int 017x", "!!float 1_0", "!!bool yes", "!!null x"])(
    "fails on %s, an explicit tag outside its type",
    (text) => {
      const reading = readYaml(text);
      expect(reading.ok ? null : reading.error).toMatch(/core schema/);
    },
  );

  it("reads an explicit tag within its type", () => {
    expect(value("[!!int '0o17', !!float '1e5', !!str 12, !!bool 'true']")).toEqual([
      15,
      100000,
      "12",
      true,
    ]);
  });

  it("tells an integer from a float when asked", () => {
    expect(value("v: 1\nw: 1.0\n", { integers: "bigint" })).toEqual({ v: 1n, w: 1 });
  });

  it("keeps the last of two equal keys, and reads the plain << as a string", () => {
    expect(value("a: 1\na: 2\n")).toEqual({ a: 2 });
    expect(value("base: &b {x: 1}\nm: {<<: *b, y: 2}\n")).toEqual({
      base: { x: 1 },
      m: { "<<": { x: 1 }, y: 2 },
    });
  });

  it("records each key that is no string, written as the core schema writes it", () => {
    const reading = readYaml(
      "records:\n  2024: a\n  yes: b\n  ok: {c~d/e: {1: x}}\n  true: c\n  2.0: d\n  ~: e\n",
    );
    expect(reading.ok && reading.value).toEqual({
      records: {
        "2024": "a",
        yes: "b",
        ok: { "c~d/e": { "1": "x" } },
        True: "c",
        "2.0": "d",
        None: "e",
      },
    });
    expect(reading.ok && reading.nonStringKeys).toEqual([
      { pointer: "/records", written: "2024", type: "integer" },
      { pointer: "/records", written: "true", type: "boolean" },
      { pointer: "/records", written: "2.0", type: "float" },
      { pointer: "/records", written: "null", type: "null" },
      { pointer: "/records/ok/c~0d~1e", written: "1", type: "integer" },
    ]);
  });

  it("keeps a key __proto__ as an own key", () => {
    const read = value("__proto__: {id: a}\n") as Record<string, unknown>;
    expect(Object.keys(read)).toEqual(["__proto__"]);
    expect(Object.getPrototypeOf(read)).toBe(Object.prototype);
  });

  it("fails on a key that is a sequence, which PyYAML refuses as unhashable", () => {
    expect(readYaml("? [a]\n: 1\n")).toEqual({ ok: false, error: "found unhashable key" });
  });

  it("fails on several documents, and reads an empty text as null", () => {
    expect(readYaml("a: 1\n---\nb: 2\n").ok).toBe(false);
    expect(value("")).toBeNull();
  });
});

describe("the documents", () => {
  it("parse JSON by the suffix .json, and YAML otherwise", () => {
    expect(readDocument("a.json", '{"id": "yes"}')).toEqual({
      ok: true,
      value: { id: "yes" },
      nonStringKeys: [],
    });
    expect(readDocument("a.yml", "id: yes\n")).toEqual({
      ok: true,
      value: { id: "yes" },
      nonStringKeys: [],
    });
    expect(readDocument("a.json", '{"id": ').ok).toBe(false);
  });

  it("read each line break as \\n", () => {
    expect(universalNewlines("a\r\nb\rc\n")).toBe("a\nb\nc\n");
  });
});

describe("the frontmatter of a note", () => {
  it("splits the frontmatter from the body", () => {
    expect(splitFrontmatter("---\nrole: memo\n---\n# Title\n")).toEqual({
      data: { role: "memo" },
      nonStringKeys: [],
      body: "# Title\n",
    });
    expect(splitFrontmatter("# No frontmatter\n")).toEqual({
      data: {},
      nonStringKeys: [],
      body: "# No frontmatter\n",
    });
  });

  it("states why a frontmatter cannot be read", () => {
    expect(frontmatterProblem("---\nrole: memo\n---\n")).toBeNull();
    expect(frontmatterProblem("# Title\n")).toBeNull();
    expect(frontmatterProblem("---\nrole: memo\n# Title\n")).toBe(
      "the frontmatter opens on --- and never closes",
    );
    expect(frontmatterProblem("---\n---\n")).toBe("the frontmatter opens on --- and never closes");
    expect(frontmatterProblem("---\n- a\n- b\n---\n")).toBe("the frontmatter is not a mapping");
    expect(frontmatterProblem("---\nday: 2026-02-30\n---\n")).toBeNull();
    expect(frontmatterProblem("---\nkey: [unclosed\n---\n")).toMatch(
      /^the frontmatter is not valid YAML/,
    );
  });
});

describe("the block anchors of a body", () => {
  it("read each caret token closing a line, a repeated name repeated", () => {
    expect(blockAnchors("A claim. ^claim\n| a |\n^table\nAgain. ^claim\nx^not\n")).toEqual([
      "claim",
      "table",
      "claim",
    ]);
  });

  it("admit trailing spaces, and the spaces that Python reads as \\s", () => {
    expect(blockAnchors("A. ^a  \nB.\u001f^b\nC.﻿^c\nD. ^d-long ^e\n")).toEqual(["a", "b", "e"]);
  });

  it("end a line at \\n only", () => {
    expect(blockAnchors("A. ^a B")).toEqual([]);
  });
});
