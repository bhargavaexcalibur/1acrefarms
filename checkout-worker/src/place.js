// A Google Maps reverse-geocoding answer -> our address form (area, city, state, PIN). Pure functions: the checkout page's
// map (checkout-test/map.js) uses them, and test/place.test.js covers them. Nothing here calls Google or stores a location.
import { INDIAN_STATES } from "./validate.js";

const key = (s) => String(s ?? "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/&/g, "and").replace(/[^a-z]/g, "");
const STATE_BY_KEY = Object.freeze({
  ...Object.fromEntries(INDIAN_STATES.map((s) => [key(s), s])),
  // other names Google (or an older map) uses
  orissa: "Odisha", pondicherry: "Puducherry", uttaranchal: "Uttarakhand", chattisgarh: "Chhattisgarh", newdelhi: "Delhi", keralam: "Kerala",
  nctofdelhi: "Delhi", delhinct: "Delhi", nationalcapitalterritoryofdelhi: "Delhi", tamilnad: "Tamil Nadu",
  andamanandnicobar: "Andaman and Nicobar Islands", dadraandnagarhaveli: "Dadra and Nagar Haveli and Daman and Diu",
  damananddiu: "Dadra and Nagar Haveli and Daman and Diu",
});
export const stateOf = (name) => STATE_BY_KEY[key(name)] || "";

const PLUS_CODE = /\b[23456789CFGHJMPQRVWX]{4,8}\+[23456789CFGHJMPQRVWX]{2,3}\b/gi;
const tidy = (s) => String(s ?? "").replace(PLUS_CODE, "").replace(/[\u0000-\u001f\u007f<>]/g, " ").replace(/\s+/g, " ")
  .replace(/^[\s,]+|[\s,]+$/g, "");

// From the smallest place to the largest. House numbers, shop and building names are left out on purpose: Google's nearest one is often
// the neighbour's, and the buyer types their own house.
const AREA_TYPES = ["route", "neighborhood", "sublocality_level_3", "sublocality_level_2", "sublocality_level_1", "sublocality"];
const CITY_TYPES = ["locality", "postal_town", "administrative_area_level_4", "administrative_area_level_3", "administrative_area_level_2"];

// results = GeocoderResponse.results, the most exact first. A part missing in the first answer comes from the next ones.
// -> { country, area, city, state, pin }; every part may be "".
export function placeFromResults(results) {
  const first = {};
  for (const r of (Array.isArray(results) ? results : []).slice(0, 12)) {
    for (const c of Array.isArray(r?.address_components) ? r.address_components : []) {
      for (const type of Array.isArray(c?.types) ? c.types : []) {
        if (type === "postal_code" && !/^[1-9]\d{5}$/.test(String(c.long_name ?? "").replace(/\s/g, ""))) continue;
        if (!first[type] && tidy(c.long_name)) first[type] = c;
      }
    }
  }
  const long = (type) => tidy(first[type]?.long_name);
  let city = "";
  for (const type of CITY_TYPES) {
    const name = long(type).replace(/\s+(district|mandal|taluka?|tehsil|subdistrict)$/i, "");
    if (name.length >= 2 && name.length <= 30 && !/\d/.test(name)) { city = name; break; }
  }
  const area = [];
  for (const type of AREA_TYPES) {
    const name = long(type);
    if (!name || /^unnamed\b/i.test(name) || key(name) === key(city) && !/\d/.test(name)) continue;
    if (!area.some((a) => a.toLowerCase() === name.toLowerCase())) area.push(name);
  }
  return {
    country: String(first.country?.short_name ?? "").toUpperCase(),
    area: area.join(", "),
    city,
    state: stateOf(long("administrative_area_level_1")),
    pin: long("postal_code").replace(/\s/g, ""),
  };
}

// The buyer's own words first, then the area from the map; the area is shortened from its end, whole parts only.
export function composeAddress(house, area, max = 200) {
  const own = tidy(house).slice(0, max);
  let out = own;
  for (const part of tidy(area).split(",").map((p) => p.trim()).filter(Boolean)) {
    if (own.toLowerCase().split(",").some((p) => p.trim() === part.toLowerCase())) continue;
    const next = out ? `${out}, ${part}` : part;
    if (next.length > max) break;
    out = next;
  }
  return out;
}

// Metres between two points: small moves of the map need no new lookup.
export function metresBetween(a, b) {
  const rad = Math.PI / 180;
  const x = (b.lng - a.lng) * rad * Math.cos(((a.lat + b.lat) / 2) * rad);
  const y = (b.lat - a.lat) * rad;
  return Math.hypot(x, y) * 6371000;
}
