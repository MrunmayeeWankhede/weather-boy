"use strict";
const $ = (id) => document.getElementById(id);
let direction = "downtown", stops = [], selected = null, state = null, mode = "demo";
let receivedAt = 0, transportFailed = false, requestGeneration = 0, ready = false;

async function api(path, body) {
  const response = await fetch(path, {method: body === undefined ? "GET" : "POST", headers: body === undefined ? {} : {"Content-Type": "application/json"}, body: body === undefined ? undefined : JSON.stringify(body), cache: "no-store", signal: AbortSignal.timeout(15000)});
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Your buddy couldn’t connect. Try again.");
  return data;
}
function error(message = "") { $("error").textContent = message; $("error").hidden = !message; }
async function action(button, fn) {
  if (button.disabled) return;
  button.disabled = true; error();
  try { await fn(); } catch (e) { error(e.message); } finally { button.disabled = false; }
}
function accept(data) { state = data; receivedAt = performance.now(); transportFailed = false; paint(); }
function clearSelection() { selected = null; $("confirm-walk").checked = false; }
function renderStops() {
  const query = $("stop-search").value.toLowerCase();
  const matches = stops.filter(s => s.name.toLowerCase().includes(query) || s.id.toLowerCase().includes(query)).slice(0, 8);
  $("stops").replaceChildren();
  for (const stop of matches) {
    const button = document.createElement("button"); button.type = "button"; button.className = "stop-option";
    button.setAttribute("aria-pressed", String(selected === stop.id));
    const dot = document.createElement("span"); dot.className = "radio"; dot.setAttribute("aria-hidden", "true");
    const name = document.createElement("span"); name.textContent = stop.name;
    const distance = document.createElement("small"); distance.textContent = mode === "demo" ? "SAMPLE" : stop.distance_m != null ? `${stop.distance_m} m away*` : `#${stop.id}`;
    button.append(dot, name, distance); button.addEventListener("click", () => { selected = stop.id; $("confirm-walk").checked = false; renderStops(); });
    $("stops").append(button);
  }
  if (!matches.length) { const p = document.createElement("p"); p.className = "empty-stops"; p.textContent = "No matching stops. Try a different search or refresh your location."; $("stops").append(p); }
}
async function loadStops(location) {
  const generation = ++requestGeneration;
  clearSelection(); stops = []; renderStops();
  const result = await api("/api/nearby", {direction, ...location});
  if (generation !== requestGeneration) return;
  stops = result.stops; selected = stops[0]?.id ?? null; renderStops();
}
document.querySelectorAll("[data-direction]").forEach(button => button.addEventListener("click", () => action(button, async () => {
  direction = button.dataset.direction;
  document.querySelectorAll("[data-direction]").forEach(b => b.setAttribute("aria-pressed", String(b === button)));
  $("stop-search").value = "";
  $("location-note").textContent = mode === "demo" ? "Sample stops in Oakland. No location needed for the demo." : "All stops for this direction. Use your location to find nearby stops.";
  await loadStops();
})));
$("stop-search").addEventListener("input", renderStops);
document.querySelectorAll("[data-adjust]").forEach(button => button.addEventListener("click", () => {
  const [id, delta] = button.dataset.adjust.split(":"); const input = $(id);
  input.value = Math.max(+input.min, Math.min(+input.max, (+input.value || 0) + +delta));
  if (id === "walk") $("confirm-walk").checked = false;
}));
$("walk").addEventListener("input", () => { $("confirm-walk").checked = false; });
$("start").addEventListener("click", () => action($("start"), async () => {
  if (!ready) throw new Error("Pair this browser before starting a trip.");
  if (!selected) throw new Error("Select your boarding stop first.");
  if (!$("walk").checkValidity() || !$("buffer").checkValidity() || $("walk").value === "" || $("buffer").value === "") throw new Error("Enter a walking time from 0–90 minutes and a buffer from 0–30 minutes.");
  if (!$("confirm-walk").checked) { $("confirm-walk").focus(); throw new Error("Check your walking time, then tick the confirmation box."); }
  accept(await api("/api/trip", {direction, stop_id: selected, walk_minutes: +$("walk").value, buffer_minutes: +$("buffer").value, walk_confirmed: true}));
}));
$("locate").addEventListener("click", () => action($("locate"), async () => {
  if (mode === "demo") { $("location-note").textContent = "Demo mode uses sample stops. Your location has not been requested."; return; }
  if (!window.isSecureContext) throw new Error("iPhone location sharing needs HTTPS. Use your configured secure companion URL.");
  if (!navigator.geolocation) throw new Error("This browser does not support location sharing. You can still choose a stop manually.");
  const position = await new Promise((resolve, reject) => navigator.geolocation.getCurrentPosition(resolve, () => reject(new Error("Location wasn’t available. Check permission, or choose your stop manually.")), {enableHighAccuracy: true, timeout: 15000, maximumAge: 0}));
  $("stop-search").value = "";
  await loadStops({lat: position.coords.latitude, lon: position.coords.longitude});
  $("location-note").textContent = "Nearby stops within 2 km. *Distance is straight-line; confirm your actual walking route and time.";
}));
$("end").addEventListener("click", () => action($("end"), async () => accept(await api("/api/end", {}))));
$("device-button").addEventListener("click", () => action($("device-button"), async () => accept(await api("/api/toggle", {}))));
document.querySelectorAll("[data-scenario]").forEach(button => button.addEventListener("click", () => action(button, async () => {
  if (!state?.active) throw new Error("Start a demo trip to try your buddy’s expressions.");
  accept(await api("/api/demo", {scenario: button.dataset.scenario}));
  document.querySelectorAll("[data-scenario]").forEach(b => b.setAttribute("aria-pressed", String(b === button)));
})));

function displayState() {
  if (!state) return {active: false, mood: "idle", arrivals: [], destination: "Downtown"};
  const elapsed = (performance.now() - receivedAt) / 1000;
  const now = state.server_time + elapsed;
  if (state.expires_at && now >= state.expires_at) return {...state, active: false, mood: "idle", arrivals: [], status: "idle"};
  const age = state.age_seconds == null ? null : state.age_seconds + elapsed;
  const stale = state.active && (transportFailed || state.status === "stale" || age === null || age > state.stale_after_seconds);
  const arrivals = state.arrivals.filter(a => a.arrival_at >= now - 30).map(a => ({...a, in_seconds: Math.max(0, a.arrival_at - now)}));
  const leave = !stale && arrivals.length ? arrivals[0].arrival_at - now - (state.walk_minutes + state.buffer_minutes) * 60 : null;
  const mood = stale ? "offline" : leave == null ? "idle" : leave <= 0 ? "leave" : leave <= 180 ? "soon" : "relaxed";
  return {...state, age_seconds: age, stale, arrivals, leave_in_seconds: leave, mood};
}
function paint() {
  const s = displayState();
  if (s.scenario) document.querySelectorAll("[data-scenario]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.scenario === s.scenario)));
  const minutes = n => Math.max(0, Math.ceil(n / 60));
  let title = "Where are we going?", tag = "READY WHEN YOU ARE", description = "Pick your stop. I’ll keep an eye on the time.";
  if (s.active) {
    if (s.stale) { title = "Let’s check again."; tag = "CONNECTION PAUSED"; description = "These estimates are unverified. Check before heading out."; }
    else if (!s.arrivals.length) { title = "Keeping an eye out."; tag = "NO PREDICTIONS YET"; description = "No predictions available. Service may still be running."; }
    else { title = s.leave_in_seconds <= 0 ? "Time to head out!" : `Leave in ${minutes(s.leave_in_seconds)} min.`; tag = s.mood === "relaxed" ? "A LITTLE TIME TO YOURSELF" : s.mood === "soon" ? "SHOES ON, ALMOST TIME" : "LET’S CATCH THAT BUS"; description = `${s.walk_minutes} min walk + ${s.buffer_minutes} min buffer. ${s.mood === "relaxed" ? "You’ve got a moment." : s.mood === "soon" ? "Your buddy is getting ready." : "Your planned departure time is here."}`; }
  }
  $("buddy-title").textContent = title; $("mood-tag").textContent = tag; $("buddy-description").textContent = description;
  document.querySelector(".buddy-panel").dataset.mood = s.mood;
  ["next-arrival", "following-arrival"].forEach((id, i) => {
    $(id).replaceChildren(document.createTextNode(s.stale || !s.arrivals[i] ? "—" : String(minutes(s.arrivals[i].in_seconds))));
    const unit = document.createElement("small"); unit.textContent = s.arrivals[i]?.kind === "scheduled" ? " min · sched." : " min"; $(id).append(unit);
  });
  $("freshness").textContent = !s.active ? "Waiting for a trip" : s.stale ? `Unverified${s.age_seconds == null ? "" : ` · ${Math.floor(s.age_seconds)}s old`}` : `${mode === "demo" ? "Demo" : "PRT"} · ${Math.floor(s.age_seconds || 0)}s ago`;
  $("active-stop").textContent = s.active ? `${s.mode === "demo" ? "Sample · " : ""}71B → ${s.destination} · ${s.stop.name}` : "A preview of your 128 × 64 OLED. Choose a trip to get started.";
  $("end").hidden = !s.active;
  $("device-status").lastChild.textContent = s.device_connected && !transportFailed ? " Keychain connected" : " Screen preview";
  drawOLED(s, minutes);
}

function drawOLED(s, minutes) {
  const c = $("oled").getContext("2d"); c.imageSmoothingEnabled = false;
  c.fillStyle = "#172d24"; c.fillRect(0, 0, 128, 64); c.fillStyle = "#d6e8ac";
  const text = (str, x, y, size = 7) => { c.font = `${size}px monospace`; c.fillText(str, x, y); };
  text(`71B > ${s.destination === "Highland Park" ? "HIGHLAND" : "DOWNTOWN"}`, 1, 7, 7);
  c.fillRect(0, 11, 128, 1);
  // Same simple character geometry as firmware; graphics fit the actual OLED resolution.
  const x = 13, y = 22; c.fillRect(x, y, 32, 26); c.fillRect(x + 4, y - 4, 24, 4); c.fillRect(x + 4, y + 26, 6, 4); c.fillRect(x + 22, y + 26, 6, 4);
  c.fillStyle = "#172d24";
  if (s.mood === "offline") { c.fillRect(x+7,y+9,6,2); c.fillRect(x+20,y+9,6,2); }
  else if (s.mood === "relaxed") { c.fillRect(x+7,y+8,6,2); c.fillRect(x+7,y+10,2,2); c.fillRect(x+11,y+10,2,2); c.fillRect(x+20,y+8,6,2); c.fillRect(x+20,y+10,2,2); c.fillRect(x+24,y+10,2,2); }
  else { c.fillRect(x+8,y+7,4,6); c.fillRect(x+21,y+7,4,6); }
  c.fillRect(x+13,y+17,7,2); if (s.mood !== "offline") { c.fillRect(x+11,y+15,2,2); c.fillRect(x+20,y+15,2,2); }
  c.fillStyle = "#d6e8ac";
  text(s.stale ? "OFFLINE" : !s.active ? "HELLO!" : !s.arrivals.length ? "WAITING" : s.leave_in_seconds <= 0 ? "LET'S GO" : "LEAVE IN", 57, 25, 7);
  text(s.stale ? "--" : !s.active ? "^_^" : !s.arrivals.length ? "--" : s.leave_in_seconds <= 0 ? "NOW" : `${minutes(s.leave_in_seconds)}m`, 57, 43, 17);
  text(s.active && !s.stale && s.arrivals.length ? `BUS ${minutes(s.arrivals[0].in_seconds)}m` : "BUS BUDDY", 57, 52, 7);
  text(s.mode === "demo" ? "DEMO / SAMPLE TIMES" : s.stale ? "STALE / CHECK PHONE" : s.active ? s.stop.name.slice(0, 25).toUpperCase() : "START ON YOUR PHONE", 1, 63, 6);
  $("oled").setAttribute("aria-label", `${s.mode === "demo" ? "Demo. " : ""}71B toward ${s.destination}. ${$("buddy-title").textContent}`);
}

async function connect() {
  const info = await api("/api/info"); mode = info.mode;
  $("mode-badge").textContent = mode === "demo" ? "Demo mode" : "PRT arrivals";
  $("demo-notice").hidden = mode !== "demo"; $("playground").hidden = mode !== "demo";
  $("start").firstChild.textContent = mode === "demo" ? "Start demo trip " : "Start my trip ";
  if (mode !== "demo") $("location-note").textContent = "Choose a stop, or share your location once to find nearby stops.";
  if (!info.authenticated) {
    if (info.local) await api("/api/login", {});
    else { $("pairing").hidden = false; return; }
  }
  $("pairing").hidden = true; ready = true;
  accept(await api("/api/state")); await loadStops();
}
$("pair-form").addEventListener("submit", event => { event.preventDefault(); action(event.submitter, async () => { await api("/api/login", {token: $("owner-token").value}); $("owner-token").value = ""; await connect(); }); });
let polling = false;
async function refresh() {
  if (!ready || polling || document.hidden) return;
  polling = true;
  try { accept(await api("/api/state")); } catch { transportFailed = true; paint(); } finally { polling = false; }
}
document.addEventListener("visibilitychange", refresh);
setInterval(refresh, 15000); setInterval(paint, 1000);
paint();
if (location.protocol === "file:") {
  error("This page needs the local Bus Buddy service. Start it with python3 -m server.app, then ");
  const link = document.createElement("a"); link.href = "http://127.0.0.1:8765"; link.textContent = "open the working demo →"; $("error").append(link);
  document.querySelectorAll("button, input").forEach(el => { el.disabled = true; });
} else connect().catch(e => error(e.message));
