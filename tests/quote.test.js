process.env.TZ = "Asia/Kolkata";

const test = require("node:test");
const assert = require("node:assert");
const q = require("../static/quote.js");

test("slotLabel shows 12 PM for noon", () => {
    assert.strictEqual(q.slotLabel(12), "12 PM");
});

test("buildQuoteUrl uses start_hour", () => {
    assert.strictEqual(
        q.buildQuoteUrl(1, "2026-12-12", 18, 2),
        "/api/quote?court_id=1&date=2026-12-12&start_hour=18&hours=2"
    );
});

test("quoteSummary displays the correct total", () => {
    assert.strictEqual(
        q.quoteSummary({
            lines: [{hour: 18, rate: 1600}, {hour: 19, rate: 1600}],
            subtotal: 3200,
            gst: 576,
            total: 3776
        }),
        "2 hours: ₹3,200 + GST ₹576 = ₹3,776"
    );
});

test("todayISO uses India timezone", () => {
    assert.strictEqual(
        q.todayISO(new Date("2026-12-12T20:00:00Z")),
        "2026-12-13"
    );
});