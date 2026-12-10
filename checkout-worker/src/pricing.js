// Prices and parcel sizes. There is no delivery fee (see DELIVERY_FEE_RUPEES).
// The Worker prices every order from this file and never from the browser. The checkout pages (/checkout/ and the
// hidden /checkout-test/) import this same file only to show the numbers before the Worker confirms them.
// No secrets here: this file is served publicly by GitHub Pages.
//
// WHAT CAN BE ORDERED AND AT WHAT PRICE lives in ONE file: ./catalogue.json (one pack per line; `sellable` switches a
// pack on or off for direct orders). The same JSON drives tools/build_pages.py (product pages, home cards, /checkout/),
// so the Worker, the site and the page can never disagree. MRPs = the 540 g Amazon.in MRPs (Rs, incl. GST);
// test/pricing.test.js fails if they drift from app.js, and the site build stops if they drift from its pages.
// The browser copy (/checkout/lib/pricing.js) is written by the build with this one import pointing at a generated
// ./catalogue.js (JSON import attributes are not in every phone browser yet); nothing else in the copy changes.
import CATALOGUE_DATA from "./catalogue.json" with { type: "json" };

export const PACK_GRAMS = 540;

export const skuOf = (code) => `1AF-${code}-${String(PACK_GRAMS).padStart(4, "0")}`;

// Problems in a catalogue document (an empty list = fine). The tests and tools/build_pages.py both insist on [].
export function catalogueProblems(doc) {
  const out = [];
  const rows = Array.isArray(doc?.packs) ? doc.packs : null;
  if (!rows || !rows.length) return ["packs: missing or empty"];
  const seen = new Set();
  rows.forEach((p, i) => {
    const at = `packs[${i}]${p && p.code ? ` (${p.code})` : ""}`;
    if (!p || typeof p !== "object") { out.push(`${at}: not an object`); return; }
    if (!/^[A-Z]{4}$/.test(p.code ?? "")) out.push(`${at}: code must be 4 capital letters`);
    if (seen.has(p.code)) out.push(`${at}: code repeated`);
    seen.add(p.code);
    if (p.sku !== skuOf(p.code)) out.push(`${at}: sku must be ${skuOf(p.code)}`);
    if (p.grams !== PACK_GRAMS) out.push(`${at}: grams must be ${PACK_GRAMS}`);
    if (!Number.isInteger(p.mrp) || p.mrp < 1) out.push(`${at}: mrp must be a whole number of rupees`);
    if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(p.slug ?? "")) out.push(`${at}: slug`);
    if (typeof p.name !== "string" || !p.name.trim()) out.push(`${at}: name`);
    if (!/^(\d{8})?$/.test(p.hsn ?? "x")) out.push(`${at}: hsn must be 8 digits or empty`);
    if (!/^[a-z0-9-]+\.jpg$/.test(p.image ?? "")) out.push(`${at}: image`);
    if (typeof p.sellable !== "boolean") out.push(`${at}: sellable must be true or false`);
  });
  return out.concat(offerProblems(doc));
}

// WEBSITE OFFERS. catalogue.json "offers" = a dated list, one entry per offer, kept after it ends (it is the price history):
//   { id, label, start, end (ISO, IST; end exclusive), prices: {CODE: rupees}, prior?: {CODE: rupees} }.
// 25-11 to 24-12-2026: the 9% "Website offer" (Bhargava via Shiva: "go 9%, except the cane jaggery").
// 01-01 to 17-01-2027: "Sankranti price" (Bhargava 10-12-2026: "lets do price cuts for Sankranthi").
// The Worker charges an offer price only inside that offer's [start, end); outside every offer, or with any problem below,
// it charges the MRP (fail closed). Rules checked here and by the tests: below the MRP, a whole number of rupees, the Rule
// of Nine (digits sum to 9), never a pack in NO_DISCOUNT (cane jaggery: Bhargava's rule, Rs 234 is its floor), only packs
// in the catalogue, no two offers overlapping. PRIOR PRICE (E-Commerce (Amendment) Rules 2026, r.4(13), in force
// 01-01-2027): an announced price reduction must show the prior price = "the lowest price ... thirty days prior to the
// announcement". Every offer starting on or after PRIOR_RULE_FROM must carry "prior" for each of its packs, and it must
// equal lowestBefore() = the lowest price this website charged in the 30 days before the offer's start (from this list).
export const NO_DISCOUNT = Object.freeze(["CBEL"]);
export const PRIOR_RULE_FROM = Date.parse("2027-01-01T00:00:00+05:30");
const DAY_MS = 86400000;
const offerList = (doc) => (Array.isArray(doc?.offers) ? doc.offers : []);

// The lowest price (rupees) of `code` on this website in the 30 days before `startMs`, from the offers list and the MRP.
// Offer prices are always below the MRP, so it is the lowest offer price that overlaps the window, else the MRP.
export function lowestBefore(doc, code, startMs) {
  const mrp = (Array.isArray(doc?.packs) ? doc.packs : []).find((p) => p?.code === code)?.mrp;
  if (!Number.isInteger(mrp)) return null;
  const from = startMs - 30 * DAY_MS;
  let low = mrp;
  for (const o of offerList(doc)) {
    const s = Date.parse(o?.start ?? ""), e = Date.parse(o?.end ?? ""), price = o?.prices?.[code];
    if (Number.isFinite(s) && Number.isFinite(e) && s < startMs && e > from && Number.isInteger(price) && price < low) low = price;
  }
  return low;
}

export function offerProblems(doc) {
  if (doc?.offer !== undefined) return ['offer: the single "offer" block was replaced by the "offers" list (10-12-2026)'];
  if (doc?.offers === undefined || doc?.offers === null) return [];
  if (!Array.isArray(doc.offers)) return ["offers: must be a list"];
  const out = [];
  const mrps = Object.fromEntries((Array.isArray(doc.packs) ? doc.packs : []).map((p) => [p?.code, p?.mrp]));
  const ids = new Set();
  const spans = [];
  doc.offers.forEach((o, i) => {
    const at = `offers[${i}]${o && o.id ? ` (${o.id})` : ""}`;
    if (!o || typeof o !== "object") { out.push(`${at}: not an object`); return; }
    if (typeof o.id !== "string" || !/^[a-z0-9-]+$/.test(o.id)) out.push(`${at}: id (lower-case letters, digits, hyphens)`);
    else if (ids.has(o.id)) out.push(`${at}: id repeated`);
    ids.add(o.id);
    const start = Date.parse(o.start ?? "");
    const end = Date.parse(o.end ?? "");
    if (!Number.isFinite(start) || !Number.isFinite(end) || !(start < end)) out.push(`${at}: start/end must be ISO dates, start before end`);
    else spans.push([start, end, at]);
    if (typeof o.label !== "string" || !o.label.trim()) out.push(`${at}: label`);
    const prices = o.prices && typeof o.prices === "object" ? o.prices : null;
    if (!prices || !Object.keys(prices).length) out.push(`${at}: prices missing`);
    for (const [code, price] of Object.entries(prices || {})) {
      if (!(code in mrps)) out.push(`${at}: ${code} is not in the catalogue`);
      else if (NO_DISCOUNT.includes(code)) out.push(`${at}: ${code} is never discounted`);
      else if (!Number.isInteger(price) || price < 1 || price >= mrps[code]) out.push(`${at}: ${code} must be a whole number of rupees below its MRP`);
      else if (price % 9 !== 0) out.push(`${at}: ${code} price ${price} breaks the Rule of Nine`);
    }
    const prior = o.prior === undefined ? null : o.prior;
    if (prior !== null && (typeof prior !== "object" || Array.isArray(prior))) out.push(`${at}: prior must be {CODE: rupees}`);
    else if (prior === null && Number.isFinite(start) && start >= PRIOR_RULE_FROM) out.push(`${at}: prior missing (r.4(13): an offer from 01-01-2027 shows the 30-day lowest price)`);
    else if (prior) {
      if (Object.keys(prior).sort().join() !== Object.keys(prices || {}).sort().join()) out.push(`${at}: prior must name exactly the packs in prices`);
      for (const [code, was] of Object.entries(prior)) {
        const want = Number.isFinite(start) ? lowestBefore(doc, code, start) : null;
        if (!Number.isInteger(was) || was !== want) out.push(`${at}: prior ${code} ${was} is not the 30-day lowest price ${want}`);
        else if (!(prices?.[code] < was)) out.push(`${at}: ${code} offer price must be below its prior price ${was}`);
      }
    }
  });
  spans.sort((x, y) => x[0] - y[0]);
  for (let i = 1; i < spans.length; i++) if (spans[i][0] < spans[i - 1][1]) out.push(`${spans[i][2]}: overlaps ${spans[i - 1][2]}`);
  return out;
}
export const OFFERS = (() => {
  if (offerProblems(CATALOGUE_DATA).length) return Object.freeze([]);
  return Object.freeze(offerList(CATALOGUE_DATA).map((o) => Object.freeze({
    id: o.id, label: o.label, start: Date.parse(o.start), end: Date.parse(o.end), startIso: o.start, endIso: o.end,
    prices: Object.freeze({ ...o.prices }), prior: o.prior ? Object.freeze({ ...o.prior }) : null,
  })));
})();
// The offer running at `now` (or null): at most one, since offers never overlap.
export const offerAt = (now = Date.now()) => OFFERS.find((o) => now >= o.start && now < o.end) || null;
export const offerActive = (now = Date.now()) => !!offerAt(now);
// The price one pack sells for at `now` (rupees, incl. GST): the running offer's price for it, otherwise the MRP.
export function unitRupees(code, now = Date.now()) {
  const p = CATALOGUE[code];
  if (!p) return null;
  return offerAt(now)?.prices[code] || p.mrp;
}
// The prior price (30-day lowest, rupees) to show next to the running offer's price for `code`, or null when none applies.
export const priorRupees = (code, now = Date.now()) => offerAt(now)?.prior?.[code] || null;

// { CODE: { name, mrp, hsn, slug, image, sku, grams, sellable } } in catalogue order. A malformed row is never
// sellable (fail closed); catalogueProblems() names it.
export const CATALOGUE = Object.freeze(Object.fromEntries((CATALOGUE_DATA.packs || []).map((p) => {
  const ok = catalogueProblems({ packs: [p] }).length === 0;
  return [p.code, Object.freeze({
    name: p.name, mrp: p.mrp, hsn: p.hsn, slug: p.slug, image: p.image, sku: p.sku, grams: p.grams,
    sellable: ok && p.sellable === true,
  })];
})));

// GST rate inside the MRP, for every pack above: 5% (invoices 1AF/26-27/0001-0003 at CGST 2.5% + SGST 2.5%, the MRP
// sheet and the Amazon listings all agree). Used only to SHOW the tax inside the MRP (src/gst.js); prices never change.
export const GST_PCT = 5;

export const LIMITS = Object.freeze({ maxQtyPerLine: 10, maxPacksPerOrder: 12 });

// Delivery: FREE on every order, anywhere in India (Bhargava 11-11-2026: "lets never charge our customers other
// than MRP"; this replaces the earlier Rs 999 / Rs 990 threshold rule). The customer pays the sum of the MRPs and
// nothing else. There is no fee function and no fee table: this one constant is all that is left, read by
// quoteCart (deliveryPaise) and by Shiprocket's shipping_charges. It must stay 0; test/pricing.test.js fails otherwise.
export const DELIVERY_FEE_RUPEES = 0;

// PIN table. No price depends on it: it only checks the address (a valid Indian PIN, the Army Postal 9xxxxx
// range refused, and a PIN that clearly contradicts the chosen state caught as a typo), so Shiprocket gets
// a deliverable address and the right state. The longest matching prefix wins.
// Source: India Post PIN allocation (first two digits): 50 = Telangana, 51-53 = Andhra Pradesh
// (Wikipedia "Postal Index Number", checked 11-11-2026). Notes:
//  - 510-514 are not allotted; AP runs 515-535.
//  - The seven mandals moved from Khammam to AP in 2014 kept their 507xxx PINs: AP or Telangana both pass.
//  - Yanam (533464) is Puducherry inside AP's Kakinada district: Puducherry, AP or Telangana all pass.
//  - Everything else in India (1xxxxx-8xxxxx) is the "rest of India" band. 9xxxxx is the Army Postal
//    Service, which couriers cannot reach, so the form rejects it.
export const PIN_TABLE = Object.freeze([
  Object.freeze({ prefix: "50", state: "Telangana", band: "AP_TS" }),
  Object.freeze({ prefix: "51", state: "Andhra Pradesh", band: "AP_TS" }),
  Object.freeze({ prefix: "52", state: "Andhra Pradesh", band: "AP_TS" }),
  Object.freeze({ prefix: "53", state: "Andhra Pradesh", band: "AP_TS" }),
  Object.freeze({ prefix: "533464", state: "Puducherry", band: "AP_TS" }),
]);

export const PIN_RE = /^[1-8][0-9]{5}$/;

export function pinInfo(pin) {
  const p = String(pin ?? "").trim();
  if (!PIN_RE.test(p)) return null;
  let best = null;
  for (const row of PIN_TABLE) {
    if (p.startsWith(row.prefix) && (!best || row.prefix.length > best.prefix.length)) best = row;
  }
  return best ? { pin: p, state: best.state, band: best.band } : { pin: p, state: null, band: "REST" };
}

const AP_TS = new Set(["Andhra Pradesh", "Telangana"]);

// true when the PIN and the chosen state clearly disagree (a typo that would misroute the parcel)
export function pinStateMismatch(pin, state) {
  const info = pinInfo(pin);
  if (!info || !state) return false;
  if (info.band === "AP_TS") return !(AP_TS.has(state) || state === info.state);
  return AP_TS.has(state);
}

// Prices a cart from CATALOGUE. items = [{code, qty}] or {CODE: qty}. Amounts in paise (integers).
// total = the sum of the selling price x qty (the MRP, or the offer price while a website offer runs at `now`), whatever
// the PIN (the PIN is checked by validate.js, not priced). Never above the MRP.
export function quoteCart(items, now = Date.now()) {
  if (!Number.isFinite(now)) now = Date.now(); // a time in ms; anything else (an old caller's PIN) = now
  const list = Array.isArray(items)
    ? items
    : Object.entries(items || {}).map(([code, qty]) => ({ code, qty }));
  const errors = [];
  const merged = new Map();
  for (const it of list) {
    const code = String(it?.code ?? "").toUpperCase();
    const qty = it?.qty;
    const item = CATALOGUE[code];
    if (!item) { errors.push({ field: "items", code: "unknown_item", item: code.slice(0, 8) }); continue; }
    if (!item.sellable) { errors.push({ field: "items", code: "not_sellable", item: code }); continue; }
    if (!Number.isInteger(qty) || qty < 1) { errors.push({ field: "items", code: "bad_qty", item: code }); continue; }
    merged.set(code, (merged.get(code) || 0) + qty);
  }
  const lines = [];
  let packs = 0;
  let subtotalRupees = 0;
  let mrpRupees = 0;
  for (const [code, qty] of merged) {
    if (qty > LIMITS.maxQtyPerLine) errors.push({ field: "items", code: "qty_over_limit", item: code });
    const { name, mrp, hsn } = CATALOGUE[code];
    const unit = unitRupees(code, now);
    const prior = priorRupees(code, now);
    lines.push({ code, sku: skuOf(code), name, grams: PACK_GRAMS, qty, unitPaise: unit * 100, mrpPaise: mrp * 100,
      ...(prior ? { priorPaise: prior * 100 } : {}), totalPaise: unit * qty * 100, hsn });
    packs += qty;
    subtotalRupees += unit * qty;
    mrpRupees += mrp * qty;
  }
  if (!lines.length && !errors.length) errors.push({ field: "items", code: "empty_cart" });
  if (packs > LIMITS.maxPacksPerOrder) errors.push({ field: "items", code: "too_many_packs" });
  return {
    ok: errors.length === 0,
    errors,
    lines,
    packs,
    subtotalPaise: subtotalRupees * 100,
    deliveryPaise: DELIVERY_FEE_RUPEES * 100, // always 0: stored on the order and sent to Shiprocket as shipping_charges
    totalPaise: (subtotalRupees + DELIVERY_FEE_RUPEES) * 100, // = sum of selling price x qty (MRP outside an offer)
    mrpTotalPaise: mrpRupees * 100,
    savedPaise: (mrpRupees - subtotalRupees) * 100, // 0 outside an offer
    offer: subtotalRupees < mrpRupees ? offerAt(now)?.label ?? null : null,
  };
}

// Parcel for Shiprocket (weight kg, dimensions cm). Measured parcels: 1 pouch about 0.6 kg in the
// 10x12 in tamper-proof bag (30x25x5 cm); 2 pouches 1.18 kg in a 30x22x8 box; 3 pouches 1.9 kg in a
// 26x21x13 box. Above 3 it is an estimate and the owner alert says "check the box before booking".
const PARCELS = [
  null,
  { weightKg: 0.6, lengthCm: 30, breadthCm: 25, heightCm: 5 },
  { weightKg: 1.18, lengthCm: 30, breadthCm: 22, heightCm: 8 },
  { weightKg: 1.9, lengthCm: 26, breadthCm: 21, heightCm: 13 },
];
export function parcelFor(packs) {
  if (!Number.isInteger(packs) || packs < 1) throw new Error("parcelFor: packs must be >= 1");
  if (packs < PARCELS.length) return { ...PARCELS[packs], estimated: false };
  const extra = packs - 3;
  return {
    weightKg: Math.round((1.9 + 0.62 * extra) * 100) / 100,
    lengthCm: 30, breadthCm: 26, heightCm: 13 + 5 * extra,
    estimated: true,
  };
}

export const rupees = (paise) => paise / 100;

// Unit sale price (LM Rules r.6(11)(i): per gram below 1 kg, rounded to 2 decimals), in paise per gram:
// TURM 396 / 540 g = 73 (Rs 0.73 per g), KPAS 92, CBEL 43, TBEL 92. Same figures as the product pages (build_pages.py).
export function unitPaisePerGram(mrpRupees, grams = PACK_GRAMS) {
  if (!Number.isInteger(mrpRupees) || mrpRupees < 0 || !Number.isInteger(grams) || grams < 1) throw new Error("unitPaisePerGram: bad input");
  return Math.floor((2 * mrpRupees * 100 + grams) / (2 * grams)); // half-up, integer maths
}
