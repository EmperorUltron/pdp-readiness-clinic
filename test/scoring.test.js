import { test } from "node:test";
import assert from "node:assert/strict";
import { AREAS, TOTAL_QUESTIONS, computeScore, level } from "../src/scoring.js";

const fill = (v) => AREAS.map((a) => a.qs.map(() => v));

test("15 questions across 5 areas", () => {
  assert.equal(AREAS.length, 5);
  assert.equal(TOTAL_QUESTIONS, 15);
});

test("all yes scores 100 with no gaps", () => {
  const r = computeScore(fill("ya"));
  assert.equal(r.total, 100);
  assert.deepEqual(r.areaScores, [100, 100, 100, 100, 100]);
  assert.equal(r.gaps.length, 0);
});

test("all 'don't know' scores 0, never NaN, and flags unknowns", () => {
  const r = computeScore(fill("tidaktahu"));
  assert.equal(r.total, 0);
  assert.ok(r.gaps.every((g) => g.unknown));
});

test("incomplete quiz returns null", () => {
  const a = fill("ya");
  a[2][1] = null;
  assert.equal(computeScore(a), null);
  assert.equal(computeScore(undefined), null);
});

test("invalid answer value is treated as unanswered", () => {
  const a = fill("ya");
  a[0][0] = "maybe";
  assert.equal(computeScore(a), null);
});

test("weights matter: missing a weight-3 control costs more than a weight-1", () => {
  const heavy = fill("ya"); heavy[1][0] = "tidak"; // RoPA, w=3
  const light = fill("ya"); light[1][1] = "tidak"; // retention, w=1
  assert.ok(computeScore(heavy).total < computeScore(light).total);
  // total weight = 32; missing 3 -> round(29/32*100) = 91, missing 1 -> round(31/32*100) = 97
  assert.equal(computeScore(heavy).total, 91);
  assert.equal(computeScore(light).total, 97);
});

test("gaps are capped at 5 and sorted by weight", () => {
  const r = computeScore(fill("tidak"));
  assert.equal(r.gaps.length, 5);
  assert.ok(r.gaps.every((g) => g.weight === 3));
});

test("level thresholds", () => {
  assert.equal(level(80), "Mostly ready");
  assert.equal(level(79), "Partly ready");
  assert.equal(level(50), "Partly ready");
  assert.equal(level(49), "Not ready");
});
