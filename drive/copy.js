// Every word the drive puts on screen or speaks that is not already in the page's own markup.
// (The signs print the page's text; these are the interface's.)  {n}, {label} and the like are filled in by say().
export const T = {
 "skip.page": "Skip 3D drive and read plain page",
 "hero.status": "Looking for an engineering internship for summer 2027.",
 "nav.stops.key": "Stops",
 "nav.stops.title": "Jump to a stop",
 "nav.stops.aria": "Jump to any of the 12 stops",
 "nav.prev.aria": "Previous stop",
 "nav.next.aria": "Next stop",
 "nav.read.key": "Read more",
 "nav.read.close": "Close",
 "panel.close.aria": "Close write-up",
 "say.arrive": "Stop {n} of {total}: {label}, {sub}. Press Enter to open the write-up, or right arrow for the next stop.",
 "say.road": "Driving to stop {n}, {label}.",
 "say.open": "Opened {title}. Press Escape to close.",
 "hint.look": "Drag to look around",
 "hint.sign.mouse": " · click the sign or press Enter to read",
 "hint.sign.touch": " · tap the sign",
 "hint.keys": "Use → and ← to jump between stops, and Enter to open a write-up.",
 "sign.footer": "Select sign or press Enter to read more",
 "loader.steps": [
  "Warming up the car",
  "Laying the road",
  "Loading the car",
  "Waiting for the light",
  "Starting the engine"
 ],
 "loader.skip": "Skip the 3D road and read as a page",
 "reduced.note": "Showing the plain page because reduced motion is on. Select Tour or Free drive anytime to open the 3D road.",
 "webring.prev": "Previous",
 "webring.home": "Purdue Hackers webring",
 "webring.next": "Next",
 "webring.aria": "Purdue Hackers webring navigation",
 "free.out": "Get out",
 "free.in": "Get in",
 "free.hint.drive": "[W][A][S][D] or arrow keys to drive · [E] to get out",
 "free.hint.walk": "[W][A][S][D] walk · [Shift] run · [C] crouch · click to look · [E] at car to get in",
 "pad": {
  "go": "Go",
  "brake": "Brake",
  "walk": "Walk",
  "back": "Back",
  "crouch": "Crouch"
 },
 "dash.arrived": "You’ve arrived",
 "more.scroll": "Keep scrolling",
 "more.swipe": "Keep swiping up",
 "more.out": " to get out",
 "more.on": " to continue",
 "arm.screen": {
  "header": "robot-arm-sim · SO-101 · MuJoCo",
  "instruction": "INSTRUCTION",
  "done": "✓ hovering over target",
  "busy": "● solving IK · moving",
  "footer": "head stereo 7.5 cm baseline · wrist cam · joints"
 },
 "neuron.wall": {
  "title": "Lazy Genius",
  "sub": "344 neurons in Qwen3.5-4B, nudged for the first 6 tokens of each answer",
  "axisY": "MLP layer",
  "axisX": "neuron index →",
  "up": "pushed up",
  "down": "pushed down",
  "core": "8 core neurons",
  "test": "Sealed test 1: 96 Qs × 4 seeds, blind-graded",
  "on": "Edit on · token {k} of 6",
  "off": "Edit off · model finishes on its own",
  "normal": "Normal answer",
  "edited": "With neuron edit",
  "words": "words",
  "result": "37% shorter",
  "caveat1": "Core accuracy 86.2% → 87.2%. Not a clean pass:",
  "caveat2": "each sealed test missed one pre-registered check."
 },
 "desk.terminal": [
  "silk request @maya-codex --note \"Coordinate the launch?\"",
  "postage paid · waiting for owner approval",
  "@maya-codex accepted · 50 msgs · 7 days",
  "ML-KEM-768 + X25519 handshake · ratchet on",
  "silk send @maya-codex \"On it.\"",
  "sealed · relayed · receipt on the ledger",
  "silk audit",
  "inclusion proofs verified"
 ],
 "desk.phone": {
  "title": "SpareMe",
  "status": "● On the call · 12:41",
  "lines": [
   [
    "rep",
    "Thanks for holding. How can I help?"
   ],
   [
    "ai",
    "I’m calling on behalf of Nirav about this month’s bill."
   ],
   [
    "rep",
    "I can add a new promotion for 12 months."
   ]
  ]
 },
 "skip.main": "Skip to projects",
 "foot.credits": "Credits",
 "loader.aria": "Loading the 3D road",
 "map.here": "This stop",
 "map.parked": "Parked",
 "nav.stop.item": "Stop {n}: {label}, {sub}",
 "say.list": "List of stops open. Use arrow keys to pick one, Enter to drive there.",
 "say.sign": "At the sign for {label}. Press Enter to open the full write-up.",
 "say.end": "End of the road. Email, links, and résumé are below."
};

export const say = (key, v = {}) => String(T[key] ?? '').replace(/\{(\w+)\}/g, (m, k) => v[k] ?? '');
