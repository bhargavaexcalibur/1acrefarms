// "Use my location" on the checkout's address form (24-12-2026).
// checkout.js imports this file only after the buyer taps the button: before that nothing is asked of the phone and
// nothing is loaded from Google. The pin stays in the middle and the map moves under it; the place
// under the pin becomes area, city, state and PIN; the buyer types the house and confirms. The form always works without
// it: a refused location, a blocked or over-limit map or an old browser ends with a short note and the usual form.
// We never keep or send the point itself: only the address the buyer confirms reaches the form (policies.html#privacy).
// The key in <meta name="maps-key"> is public by design: it works only on our website and only for this map.
import { composeAddress, metresBetween, placeFromResults } from "../checkout-worker/src/place.js";

const MAP_LANGS = new Set(["bn", "en", "gu", "hi", "kn", "ml", "mr", "ne", "pa", "ta", "te", "ur"]); // languages Google has
const MAX_LOOKUPS = 30; // per page view: nobody needs more to find one door
const fail = (step) => Object.assign(new Error(step), { step });

let loading = null;
function loadGoogle(key, lang) {
  loading ||= new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(fail("map_failed")), 15000);
    window.oneacreMapReady = () => { clearTimeout(timer); resolve(window.google.maps); };
    const s = document.createElement("script");
    s.src = "https://maps.googleapis.com/maps/api/js?" + new URLSearchParams({
      key, v: "quarterly", loading: "async", callback: "oneacreMapReady", region: "IN", language: MAP_LANGS.has(lang) ? lang : "en",
    });
    s.onerror = () => { clearTimeout(timer); reject(fail("map_failed")); };
    document.head.append(s);
  });
  loading.catch(() => { loading = null; }); // the next tap may try again
  return loading;
}

const locate = () => new Promise((resolve, reject) => {
  if (!navigator.geolocation) { reject(fail("denied")); return; }
  setTimeout(() => reject(fail("denied")), 25000); // some in-app browsers never answer at all
  navigator.geolocation.getCurrentPosition(
    (p) => resolve({ lat: p.coords.latitude, lng: p.coords.longitude, accuracy: p.coords.accuracy || 0 }),
    () => reject(fail("denied")),
    { enableHighAccuracy: true, timeout: 15000, maximumAge: 60000 },
  );
});

let map = null;
let refused = false; // Google turned the key down: a second try would only show its own grey error box
let last = null; // { point, place } of the latest lookup
let turn = 0;
let lookups = 0;
let look = null; // looks up the place under the pin

// ui: { box, canvas, found, house, use } elements; say(key | "") shows a line of ours; track(step) counts a step in GA4
// (no address, no point). onUse({ address, city, state, pin }) fills the form. Rejects with { step } when there is no map.
export async function openMap(ui, { key, lang, say, track, onUse }) {
  if (refused) throw fail("map_failed");
  say("mapFinding");
  window.gm_authFailure = () => { refused = true; ui.box.dispatchEvent(new CustomEvent("mapfail")); };
  const [maps, here] = await Promise.all([loadGoogle(key, lang), locate()]);
  if (refused) throw fail("map_failed");
  const zoom = here.accuracy > 2000 ? 14 : here.accuracy > 200 ? 16 : 18;
  ui.canvas.hidden = false;
  if (map) {
    map.setCenter(here);
    map.setZoom(zoom);
    setTimeout(look, 400); // the map does not always report a move
    return;
  }
  const { Map } = await maps.importLibrary("maps");
  const { Geocoder } = await maps.importLibrary("geocoding");
  const geocoder = new Geocoder();
  map = new Map(ui.canvas.querySelector(".co-map-area"), {
    center: { lat: here.lat, lng: here.lng }, zoom, minZoom: 5, gestureHandling: "greedy", disableDefaultUI: true, zoomControl: true, clickableIcons: false,
  });

  function show(place) {
    const line = place ? [place.area, place.city, place.state, place.pin].filter(Boolean).join(", ") : "";
    const abroad = Boolean(place?.country) && place.country !== "IN";
    const good = !abroad && Boolean(line) && Boolean(place.state);
    say(good ? "mapHint" : abroad ? "mapOutside" : "mapNone");
    ui.found.textContent = good ? line : "";
    ui.use.disabled = !good;
  }

  look = async function lookUp() {
    if (ui.canvas.hidden) return; // the buyer has closed the map
    const c = map.getCenter();
    const point = { lat: c.lat(), lng: c.lng() };
    if (last && (metresBetween(last.point, point) < 6 || lookups >= MAX_LOOKUPS)) { show(last.place); return; }
    lookups += 1;
    const mine = ++turn;
    ui.use.disabled = true;
    say("mapFinding");
    let place = null;
    try {
      const r = await geocoder.geocode({ location: point, language: "en", region: "IN" });
      place = placeFromResults(r.results);
    } catch (e) {
      if (e?.code === "OVER_QUERY_LIMIT" || e?.code === "REQUEST_DENIED") { if (mine === turn) ui.box.dispatchEvent(new CustomEvent("mapfail")); return; }
    }
    if (mine !== turn) return; // the map has moved on since
    last = { point, place };
    if (!ui.canvas.hidden) show(place);
  };
  let wait = 0;
  map.addListener("dragstart", () => ui.canvas.classList.add("moving"));
  map.addListener("idle", () => { ui.canvas.classList.remove("moving"); clearTimeout(wait); wait = setTimeout(look, 350); });

  ui.use.addEventListener("click", () => {
    if (!last?.place || ui.use.disabled) return;
    const { area, city, state, pin } = last.place;
    track("used");
    onUse({ address: composeAddress(ui.house.value, area), city, state, pin });
  });
}
