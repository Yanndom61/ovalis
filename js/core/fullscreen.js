/** Plein écran + verrouillage paysage, quand le téléphone le permet. */

let wanted = false;
let banner = null;

export function fullscreenOn() {
  return !!document.fullscreenElement;
}

export async function enterFullscreen() {
  wanted = true;
  const root = document.documentElement;
  try {
    if (!document.fullscreenElement) await root.requestFullscreen();
  } catch {
    wanted = false;
    return false;
  }
  try {
    await screen.orientation?.lock?.("landscape");
  } catch {
    /* Certains navigateurs refusent le verrou hors application installée. */
  }
  hidePrompt();
  return true;
}

export async function toggleFullscreen() {
  if (document.fullscreenElement) {
    wanted = false;
    try { await document.exitFullscreen(); } catch { /* déjà sorti */ }
    return false;
  }
  return enterFullscreen();
}

export function watchFullscreenExit() {
  document.addEventListener("fullscreenchange", () => {
    if (!document.fullscreenElement && wanted) showPrompt();
    else hidePrompt();
  });
}

function icon() {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("width", "22");
  svg.setAttribute("height", "22");
  svg.setAttribute("aria-hidden", "true");
  svg.innerHTML = "<path fill='currentColor' d='M4 9V4h5v2H6v3H4zm10-5h5v5h-2V6h-3V4zM4 15h2v3h3v2H4v-5zm14 3v-3h2v5h-5v-2h3z'/>";
  svg.style.verticalAlign = "middle";
  svg.style.marginRight = "8px";
  return svg;
}

export function fillFullscreen(btn) {
  btn.classList.add("fs-choice");
  btn.replaceChildren(icon(), document.createTextNode(fullscreenOn() ? " Quitter le plein écran" : " Plein écran"));
}

export function fullscreenButton(label) {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "choice fs-choice";
  btn.append(icon(), document.createTextNode(label || (fullscreenOn() ? "Quitter le plein écran" : "Plein écran")));
  btn.addEventListener("click", (event) => {
    event.stopPropagation();
    toggleFullscreen();
  });
  return btn;
}

function showPrompt() {
  if (banner) return;
  banner = document.createElement("div");
  banner.className = "fs-prompt";
  const text = document.createElement("p");
  text.textContent = "Plein écran quitté.";
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "choice primary";
  btn.textContent = "Revenir en plein écran";
  btn.addEventListener("click", () => enterFullscreen());
  banner.append(text, btn);
  document.body.append(banner);
}

function hidePrompt() {
  banner?.remove();
  banner = null;
}
