/** Heure réelle, ou une heure imposée pour les essais. */

let forcedHour = null;

export function setHour(hour) {
  forcedHour = hour == null ? null : ((Math.floor(hour) % 24) + 24) % 24;
}

export function hourNow() {
  if (forcedHour != null) return forcedHour;
  return new Date().getHours();
}

export function timeBand() {
  const h = hourNow();
  if (h >= 20 || h < 6) return "night";
  if (h >= 17) return "evening";
  return "day";
}

export function battlePlace(mapId) {
  if (mapId === "sentier") return "grass";
  if (mapId === "portbrume") return "water";
  if (mapId === "lab" || mapId === "relais" || mapId === "echoppe" || mapId === "maison") return "indoor";
  return "town";
}
