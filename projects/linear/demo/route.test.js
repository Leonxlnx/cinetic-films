import test from "node:test";
import assert from "node:assert/strict";
import { line2 } from "./route.js";
import { replay } from "./replay.js";

test("Line 2 stops at Harbor", () => {
  const trip = replay(line2);
  const stop = trip.next("West End");
  assert.equal(stop, "Harbor");
  assert.equal(trip.next(stop), "Pier 8");
  assert.ok(trip.dwell(stop) > 0);
});
