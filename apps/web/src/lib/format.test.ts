import { describe, expect, it } from "vitest";
import { formatMs, formatPercent } from "./format";

describe("format helpers", () => {
  it("formats percentages", () => {
    expect(formatPercent(0.457)).toBe("45.7%");
  });

  it("handles missing latency", () => {
    expect(formatMs(undefined)).toBe("n/a");
  });
});

