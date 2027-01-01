// Expected delivery window for an order: we ship on the next working day after payment, then the usual delivery time
// for the area (policies.html "Usual delivery time after dispatch"): 2–4 days in Andhra Pradesh and Telangana, 4–7 days
// in the rest of India, up to 10 days in the North-East, Himachal Pradesh, Uttarakhand, J&K, Ladakh and the islands. Shown on the success page and in
// the customer e-mail, so the buyer has a date for the late-delivery promise in policies.html ("later than the usual
// delivery time for your area").
// Pure functions, no I/O; the hidden page imports this same file.
//
// Day counting, in India time (IST): the payment day is day 0. Working days are Monday to Saturday, so dispatch is the
// next day that is not a Sunday: a Monday-to-Friday payment ships the next day (Friday ships Saturday), a Saturday or
// Sunday payment ships on Monday (policies.html: "Saturday and Sunday orders ship on Monday"). Transit counts plain
// calendar days from the dispatch day, exactly as the policy's "usual delivery time after dispatch" table reads, so
// the latest date shown ("to") is exactly the policy's own benchmark for a late order, never later. Couriers do not
// deliver on Sundays, so an earliest date ("from") that falls on a Sunday is shown as the Monday after it; "to" is
// never moved, and every area's range is at least 2 days wide, so "from" never passes "to".
// Public holidays are not known to this code (we do not dispatch on them, as policies.html says); policies.html also
// says weather, strikes and festival rush can add a few days.
import { pinInfo } from "./pricing.js";

// Dispatch on the next working day after payment: [earliest, latest] working days after day 0.
export const DISPATCH_WORKING_DAYS = Object.freeze([1, 1]);

// Areas and days, from policies.html. REMOTE is "up to 10 days" there; it starts at the rest of India's 4.
export const DELIVERY_ZONES = Object.freeze({
  AP_TS: Object.freeze({ days: Object.freeze([2, 4]), area: "Andhra Pradesh and Telangana" }),
  REST: Object.freeze({ days: Object.freeze([4, 7]), area: "Rest of India" }),
  REMOTE: Object.freeze({ days: Object.freeze([4, 10]), area: "North-East, Himachal Pradesh, Uttarakhand, J&K, Ladakh and islands" }),
});

// Which area a PIN is in.
//  - The AP/TS band of the PIN table in pricing.js (50 Telangana, 51-53 Andhra Pradesh, 533464 Yanam): AP_TS.
//  - REMOTE, by the India Post PIN allocation (first two digits = postal circle, first three = sorting district; the
//    same source as the PIN table): 18 and 19 = Jammu & Kashmir circle, which includes Ladakh (Leh 194101,
//    Kargil 194103); 737 = Sikkim (the West Bengal circle's 70-74 range, Gangtok 737101); 744 = Andaman & Nicobar
//    Islands (also in the West Bengal circle's range, Port Blair 744101); 78 = Assam; 79 = the other North-East states
//    (790-792 Arunachal Pradesh, 793-794 Meghalaya, 795 Manipur, 796 Mizoram, 797-798 Nagaland, 799 Tripura);
//    682551-682559 = Lakshadweep (inside the Kerala circle's 67-69 range, Kavaratti 682555): exactly these nine PINs,
//    not a prefix, so 682550 and 682560 stay rest of India. Since January 2027 also the hill states, as on our Amazon
//    delivery settings: 17 = Himachal Pradesh; 248, 249, 263 and 2625 = Uttarakhand only.
//  - HILL_SHARED: 244, 246, 247 and 262 hold both Uttarakhand and western Uttar Pradesh PINs (244712 Kashipur but
//    244001 Moradabad; 247667 Roorkee but 247001 Saharanpur), so these PINs give both areas and the state on the
//    order decides; with no state the wider window is shown.
//  - Everything else: rest of India.
const REMOTE_PIN_PREFIXES = Object.freeze(["17", "18", "19", "248", "249", "2625", "263", "737", "744", "78", "79"]);
const HILL_SHARED_PIN_PREFIXES = Object.freeze(["244", "246", "247", "262"]);
const LAKSHADWEEP_PIN = /^68255[1-9]$/;
export function zonesForPin(pin) {
  const info = pinInfo(pin);
  if (!info) return null;
  if (info.band === "AP_TS") return ["AP_TS"];
  if (LAKSHADWEEP_PIN.test(info.pin) || REMOTE_PIN_PREFIXES.some((p) => info.pin.startsWith(p))) return ["REMOTE"];
  if (HILL_SHARED_PIN_PREFIXES.some((p) => info.pin.startsWith(p))) return ["REST", "REMOTE"];
  return ["REST"];
}

// Which area a state is in (the state names of validate.js INDIAN_STATES, as the checkout form sends them).
const AP_TS_STATES = new Set(["Andhra Pradesh", "Telangana"]);
const REMOTE_STATES = new Set([
  "Himachal Pradesh", "Uttarakhand", "Jammu and Kashmir", "Ladakh",
  "Assam", "Arunachal Pradesh", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Tripura", "Sikkim",
  "Andaman and Nicobar Islands", "Lakshadweep",
]);
export function zonesForState(state) {
  if (!state) return null;
  if (AP_TS_STATES.has(state)) return ["AP_TS"];
  if (REMOTE_STATES.has(state)) return ["REMOTE"];
  return ["REST"];
}

// PIN and state agree -> the area both allow; they disagree (a typo the form did not catch) -> all areas either
// allows, i.e. the wider window. A state that the PIN table itself gives for the PIN is agreement too: Yanam
// (533464) is Puducherry, inside the Andhra Pradesh PIN band, so it keeps the PIN's area.
export function deliveryZones(pin, state) {
  const byPin = zonesForPin(pin);
  if (!byPin) return null;
  if (state && pinInfo(pin).state === state) return byPin;
  const byState = zonesForState(state);
  if (!byState) return byPin;
  const both = byPin.filter((z) => byState.includes(z));
  return both.length ? both : [...new Set([...byPin, ...byState])];
}

const DAY_MS = 24 * 3600 * 1000;
const IST_MS = 5.5 * 3600 * 1000;
// midnight UTC of the IST calendar day that contains `ms`
const istDay = (ms) => {
  const d = new Date(ms + IST_MS);
  return Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate());
};
const isSunday = (dayMs) => new Date(dayMs).getUTCDay() === 0;
// n working days (Monday to Saturday) after dayMs: Sundays are skipped.
export function addWorkingDays(dayMs, n) {
  let d = dayMs;
  for (let left = n; left > 0;) {
    d += DAY_MS;
    if (!isSunday(d)) left--;
  }
  return d;
}
const isoDay = (dayMs) => new Date(dayMs).toISOString().slice(0, 10);

// { from: "YYYY-MM-DD", to: "YYYY-MM-DD", days: [lo, hi], zones } or null when the PIN is not a valid Indian PIN.
export function expectedDelivery({ paidAt, pin, state }) {
  const zones = deliveryZones(pin, state);
  if (!zones || !Number.isFinite(paidAt)) return null;
  const lo = Math.min(...zones.map((z) => DELIVERY_ZONES[z].days[0]));
  const hi = Math.max(...zones.map((z) => DELIVERY_ZONES[z].days[1]));
  const day0 = istDay(paidAt);
  const earliest = addWorkingDays(day0, DISPATCH_WORKING_DAYS[0]) + lo * DAY_MS;
  const from = isSunday(earliest) ? earliest + DAY_MS : earliest; // no Sunday deliveries: the Monday after
  const to = addWorkingDays(day0, DISPATCH_WORKING_DAYS[1]) + hi * DAY_MS; // the policy benchmark, never moved
  return { from: isoDay(from), to: isoDay(to), days: [lo, hi], zones };
}
