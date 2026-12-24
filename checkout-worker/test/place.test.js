import { test } from "node:test";
import assert from "node:assert/strict";
import { composeAddress, metresBetween, placeFromResults, stateOf } from "../src/place.js";
import { INDIAN_STATES, validateCustomer } from "../src/validate.js";

const c = (long_name, types, short_name = long_name) => ({ long_name, short_name, types });
const IN = c("India", ["country", "political"], "IN");

test("stateOf: every state in our list, and the other names maps use", () => {
  for (const s of INDIAN_STATES) assert.equal(stateOf(s), s);
  assert.equal(stateOf("Jammu & Kashmir"), "Jammu and Kashmir");
  assert.equal(stateOf("Orissa"), "Odisha");
  assert.equal(stateOf("Keralam"), "Kerala"); // what Google Maps calls the state since 2026
  assert.equal(stateOf("National Capital Territory of Delhi"), "Delhi");
  assert.equal(stateOf("Daman and Diu"), "Dadra and Nagar Haveli and Daman and Diu");
  assert.equal(stateOf("Bagmati"), "");
  assert.equal(stateOf(undefined), "");
});

test("a street in a town: area, city, state and PIN, in the order an Indian address is written; never the nearest house number", () => {
  const p = placeFromResults([{ address_components: [
    c("12", ["street_number"]), c("Station Road", ["route"]), c("Prakash Nagar", ["sublocality_level_1", "sublocality", "political"]),
    c("Narasaraopet", ["locality", "political"]), c("Palnadu", ["administrative_area_level_3", "political"]),
    c("Andhra Pradesh", ["administrative_area_level_1", "political"], "AP"), IN, c("522601", ["postal_code"]) ] }]);
  assert.deepEqual(p, { country: "IN", area: "Station Road, Prakash Nagar", city: "Narasaraopet", state: "Andhra Pradesh", pin: "522601" });
});

test("plus codes, unnamed roads and shop names never reach the address; missing parts come from the next answer", () => {
  const p = placeFromResults([
    { address_components: [c("7VX9+2QC", ["plus_code"]), c("Sri Sai Medicals", ["establishment", "point_of_interest"]),
      c("Unnamed Road", ["route"]), c("Chirumamilla", ["locality", "political"]), IN] },
    { address_components: [c("Telangana", ["administrative_area_level_1", "political"]), c("500 081", ["postal_code"]), IN] },
  ]);
  assert.deepEqual(p, { country: "IN", area: "", city: "Chirumamilla", state: "Telangana", pin: "500081" });
});

test("no town in the answer: the mandal or district name is used; the city never holds digits or more than 30 letters", () => {
  const p = placeFromResults([{ address_components: [c("Sector 21 of a very long township name", ["locality"]), c("Palnadu District", ["administrative_area_level_3"]),
    c("Andhra Pradesh", ["administrative_area_level_1"]), IN] }]);
  assert.equal(p.city, "Palnadu");
  assert.equal(p.pin, "");
});

test("outside India, empty and broken answers do not throw", () => {
  assert.equal(placeFromResults([{ address_components: [c("Nepal", ["country"], "NP")] }]).country, "NP");
  for (const bad of [null, undefined, [], [{}], [{ address_components: [null, { types: null }] }]]) {
    assert.deepEqual(placeFromResults(bad), { country: "", area: "", city: "", state: "", pin: "" });
  }
});

test("composeAddress: the buyer's words first, no part twice, whole parts only, at most 200 letters", () => {
  assert.equal(composeAddress("Flat 5, 2nd floor, near temple", "Station Road, Prakash Nagar"), "Flat 5, 2nd floor, near temple, Station Road, Prakash Nagar");
  assert.equal(composeAddress("12, Station Road", "Station Road, Prakash Nagar"), "12, Station Road, Prakash Nagar");
  assert.equal(composeAddress("  <b>7 </b> ", ""), "b 7 /b");
  const long = composeAddress("x".repeat(180), "Station Road, A Very Long Area Name Indeed");
  assert.equal(long, `${"x".repeat(180)}, Station Road`);
  assert.equal(composeAddress("y".repeat(250), "Station Road").length, 200);
});

test("what the map fills passes the Worker's own form rules", () => {
  const p = placeFromResults([{ address_components: [c("Station Road", ["route"]), c("Narasaraopet", ["locality"]),
    c("Andhra Pradesh", ["administrative_area_level_1"]), IN, c("522601", ["postal_code"])] }]);
  const v = validateCustomer({ name: "Test Buyer", phone: "9876543210", email: "buyer@example.com",
    address: composeAddress("Flat 5", p.area), city: p.city, state: p.state, pin: p.pin });
  assert.deepEqual(v.errors, []);
});

test("metresBetween: about 111 km for a degree of latitude, 0 for the same point", () => {
  assert.ok(Math.abs(metresBetween({ lat: 16, lng: 80 }, { lat: 17, lng: 80 }) - 111195) < 200);
  assert.equal(metresBetween({ lat: 16, lng: 80 }, { lat: 16, lng: 80 }), 0);
});
