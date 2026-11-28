/** Sprites pixel : même taille, agrandis sans flou. */

import { SPECIES_ORDER } from "../data/creatures.js";
import { isSolid, tileAt } from "../data/maps.js";
import { timeBand } from "../core/clock.js";

const images = new Map();

function embedded() {
  return globalThis.OVALIS_EMBEDDED || {};
}

export function assetUrl(path) {
  return embedded()[path] || path;
}

function loadOne(path) {
  return new Promise((resolve) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => resolve(null);
    img.src = assetUrl(path);
  });
}

const CASTS = ["hero", "heroine", "professor", "rival"];
const DIRS = ["down", "left", "right", "up"];
const BANDS = ["day", "evening", "night"];
const PROPS = ["house-red", "house-blue", "house-lab", "fountain", "tree", "planter"];

const TILE_SRC = 16;
const TILES = {
  grass: 0, grass2: 1,
  path: 2, pathN: 3, pathE: 4, pathS: 5, pathW: 6,
  pathNE: 7, pathNW: 8, pathSE: 9, pathSW: 10, pathNS: 11, pathEW: 12,
  tall: 13, flowers: 14, fence: 15, fencePost: 16, fenceV: 17,
  treeTL: 18, treeTR: 19, treeBL: 20, treeBR: 21,
  water: 22, water2: 23,
  shoreN: 24, shoreE: 25, shoreS: 26, shoreW: 27,
  shoreNE: 28, shoreNW: 29, shoreSE: 30, shoreSW: 31,
  dock: 32, soil: 33,
  roofRed: 34, roofRedL: 35, roofRedR: 36,
  roofBlue: 37, roofBlueL: 38, roofBlueR: 39,
  roofTeal: 40, roofTealL: 41, roofTealR: 42,
  roofGreen: 43, roofGreenL: 44, roofGreenR: 45,
  wall: 46, window: 47, windowCross: 48, door: 49, doorBlue: 50, sign: 51,
  fountain: 52, fountainMid: 53,
  floor: 54, floor2: 55, inWall: 56, inWindow: 57, machine: 58, shelf: 59, table: 60, bed: 61,
  caveFloor: 62, caveWall: 63, grave: 64,
};
const ROOF = { r: TILES.roofRed, R: TILES.roofBlue, Q: TILES.roofTeal, G: TILES.roofGreen };

export async function loadAllAssets() {
  const paths = ["./assets/tiles/tileset.png"];
  for (const name of PROPS) paths.push(`./assets/props/${name}.png`);
  for (const id of SPECIES_ORDER) {
    paths.push(`./assets/creatures/${id}-front.png`, `./assets/creatures/${id}-back.png`);
  }
  for (const cast of CASTS) {
    for (const dir of DIRS) {
      for (let frame = 0; frame < 3; frame++) {
        paths.push(`./assets/people/${cast}-${dir}-${frame}.png`, `./assets/people/${cast}-${dir}-${frame}-mask.png`);
      }
    }
  }
  for (const band of BANDS) paths.push(`./assets/battle/field-${band}.png`);
  paths.push("./assets/maps/valclair.png", "./assets/maps/sentier.png", "./assets/maps/lab.png");
  await Promise.all(paths.map(async (path) => {
    const img = await loadOne(path);
    if (img) images.set(path, img);
  }));
}

export function getImage(path) {
  return images.get(path) || null;
}

function blit(ctx, img, dx, dy, dw, dh, sx = 0, sy = 0, sw = img?.width, sh = img?.height) {
  if (!img) return;
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(img, sx, sy, sw, sh, dx, dy, dw, dh);
}

function at(map, x, y) {
  if (!map || y < 0 || x < 0 || y >= map.h || x >= map.w) return "#";
  return map.tiles[y][x];
}

function isPath(code) {
  return code === "p" || code === "d" || code === "D" || code === "x" || code === "s";
}

function isWater(code) {
  return code === "w";
}

function edgeTile(openN, openE, openS, openW, center, n, e, s, w, ne, nw, se, sw, ns, ew) {
  if (openN && openE && openS && openW) return center;
  if (!openN && openE && openS && openW) return n;
  if (openN && !openE && openS && openW) return e;
  if (openN && openE && !openS && openW) return s;
  if (openN && openE && openS && !openW) return w;
  if (!openN && !openE && openS && openW) return ne;
  if (!openN && openE && openS && !openW) return nw;
  if (openN && !openE && !openS && openW) return se;
  if (openN && openE && !openS && !openW) return sw;
  if (!openN && openE && !openS && openW) return ns;
  if (openN && !openE && openS && !openW) return ew;
  return center;
}

function tileIndex(map, x, y, now = 0) {
  const code = at(map, x, y);
  const indoors = !!map.indoors;
  const h = (x * 3 + y) % 2;
  if (code === "p") {
    return edgeTile(
      isPath(at(map, x, y - 1)), isPath(at(map, x + 1, y)), isPath(at(map, x, y + 1)), isPath(at(map, x - 1, y)),
      TILES.path, TILES.pathN, TILES.pathE, TILES.pathS, TILES.pathW,
      TILES.pathNE, TILES.pathNW, TILES.pathSE, TILES.pathSW, TILES.pathNS, TILES.pathEW,
    );
  }
  if (code === "w") {
    const frame = Math.floor(now * 2) % 2 ? TILES.water2 : TILES.water;
    const shaped = edgeTile(
      isWater(at(map, x, y - 1)) || at(map, x, y - 1) === "F",
      isWater(at(map, x + 1, y)) || at(map, x + 1, y) === "F",
      isWater(at(map, x, y + 1)) || at(map, x, y + 1) === "F",
      isWater(at(map, x - 1, y)) || at(map, x - 1, y) === "F",
      frame, TILES.shoreN, TILES.shoreE, TILES.shoreS, TILES.shoreW,
      TILES.shoreNE, TILES.shoreNW, TILES.shoreSE, TILES.shoreSW, frame, frame,
    );
    return shaped;
  }
  if (ROOF[code]) {
    const base = ROOF[code];
    const left = at(map, x - 1, y) === code;
    const right = at(map, x + 1, y) === code;
    if (!left && right) return base + 1;
    if (left && !right) return base + 2;
    return base;
  }
  switch (code) {
    case ",": return TILES.flowers;
    case "t": return TILES.tall;
    case "=": return h ? TILES.fencePost : TILES.fence;
    case "|": return TILES.fenceV;
    case "s": return TILES.sign;
    case "n": return indoors ? TILES.inWindow : TILES.window;
    case "H": return TILES.windowCross;
    case "d": return TILES.door;
    case "D": return TILES.doorBlue;
    case "c": return TILES.table;
    case "k": return TILES.machine;
    case "h": return TILES.shelf;
    case "m": return TILES.bed;
    case "f": return h ? TILES.floor2 : TILES.floor;
    case "b":
    case "L": return indoors ? TILES.inWall : TILES.wall;
    case "o": return TILES.fountain;
    case "F": return TILES.fountainMid;
    case "u": return TILES.soil;
    case "x": return TILES.dock;
    case "v": return TILES.caveFloor;
    case "V": return TILES.caveWall;
    case "z": return TILES.grave;
    case "#": return h ? TILES.grass2 : TILES.grass;
    default: return indoors ? (h ? TILES.floor2 : TILES.floor) : (h ? TILES.grass2 : TILES.grass);
  }
}

function debugGrid() {
  try {
    return /(?:\?|&)debug=1(?:&|$)/.test(location.search) || globalThis.OVALIS_DEBUG === true;
  } catch {
    return false;
  }
}

function drawPaintedMap(ctx, map, cam, viewW, viewH, tileSize, now) {
  const img = map.image && getImage(map.image);
  if (!img) return false;
  const mw = map.w * tileSize;
  const mh = map.h * tileSize;
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(img, Math.round(-cam.x), Math.round(-cam.y), mw, mh);
  const band = timeBand();
  if (!map.indoors && band === "evening") {
    ctx.fillStyle = "rgba(190, 90, 30, 0.18)";
    ctx.fillRect(0, 0, viewW, viewH);
  } else if (!map.indoors && band === "night") {
    ctx.fillStyle = "rgba(4, 8, 28, 0.62)";
    ctx.fillRect(0, 0, viewW, viewH);
    ctx.fillStyle = "#e4ff7a";
    for (let i = 0; i < 14; i++) {
      const fx = (i * 83 + Math.floor(now * 18)) % Math.max(1, viewW);
      const fy = (i * 47 + Math.floor(now * 11)) % Math.max(1, viewH);
      ctx.fillRect(fx, fy, 2, 2);
    }
  }
  if (debugGrid()) {
    const x0 = Math.max(0, Math.floor(cam.x / tileSize) - 1);
    const y0 = Math.max(0, Math.floor(cam.y / tileSize) - 1);
    const x1 = Math.min(map.w - 1, Math.ceil((cam.x + viewW) / tileSize) + 1);
    const y1 = Math.min(map.h - 1, Math.ceil((cam.y + viewH) / tileSize) + 1);
    ctx.save();
    ctx.translate(Math.round(-cam.x), Math.round(-cam.y));
    for (let y = y0; y <= y1; y++) {
      for (let x = x0; x <= x1; x++) {
        const tile = tileAt(map, x, y);
        let fill = null;
        if (tile === "t") fill = "rgba(40, 170, 50, 0.38)";
        else if (tile === "d" || tile === "D") fill = "rgba(40, 90, 255, 0.45)";
        else if (tile === "s") fill = "rgba(240, 200, 40, 0.5)";
        else if (isSolid(map, x, y)) fill = "rgba(220, 30, 30, 0.33)";
        if (!fill) continue;
        ctx.fillStyle = fill;
        ctx.fillRect(x * tileSize, y * tileSize, tileSize, tileSize);
      }
    }
    ctx.strokeStyle = "rgba(255, 0, 255, 0.75)";
    ctx.lineWidth = 1;
    ctx.beginPath();
    for (let x = x0; x <= x1 + 1; x++) {
      ctx.moveTo(x * tileSize, y0 * tileSize);
      ctx.lineTo(x * tileSize, (y1 + 1) * tileSize);
    }
    for (let y = y0; y <= y1 + 1; y++) {
      ctx.moveTo(x0 * tileSize, y * tileSize);
      ctx.lineTo((x1 + 1) * tileSize, y * tileSize);
    }
    ctx.stroke();
    ctx.restore();
  }
  return true;
}

export function drawWorld(ctx, map, cam, viewW, viewH, tileSize, now) {
  if (drawPaintedMap(ctx, map, cam, viewW, viewH, tileSize, now)) return true;
  const sheet = getImage("./assets/tiles/tileset.png");
  if (!sheet) return false;
  const band = timeBand();
  const x0 = Math.max(0, Math.floor(cam.x / tileSize) - 1);
  const y0 = Math.max(0, Math.floor(cam.y / tileSize) - 1);
  const x1 = Math.min(map.w - 1, Math.ceil((cam.x + viewW) / tileSize) + 1);
  const y1 = Math.min(map.h - 1, Math.ceil((cam.y + viewH) / tileSize) + 1);
  ctx.imageSmoothingEnabled = false;
  ctx.fillStyle = map.indoors ? "#e4d2b0" : "#6fba43";
  ctx.fillRect(0, 0, viewW, viewH);
  for (let y = y0; y <= y1; y++) {
    for (let x = x0; x <= x1; x++) {
      const index = tileIndex(map, x, y, now);
      blit(ctx, sheet, x * tileSize - cam.x, y * tileSize - cam.y, tileSize, tileSize, index * TILE_SRC, 0, TILE_SRC, TILE_SRC);
    }
  }
  for (let y = y0; y <= y1; y++) {
    for (let x = x0; x <= x1; x++) {
      if (map.tiles[y][x] !== "#" || (x + y) % 2 !== 0) continue;
      const dx = x * tileSize - cam.x - tileSize * 0.5;
      const dy = y * tileSize - cam.y - tileSize;
      blit(ctx, sheet, dx, dy, tileSize, tileSize, TILES.treeTL * TILE_SRC, 0, TILE_SRC, TILE_SRC);
      blit(ctx, sheet, dx + tileSize, dy, tileSize, tileSize, TILES.treeTR * TILE_SRC, 0, TILE_SRC, TILE_SRC);
      blit(ctx, sheet, dx, dy + tileSize, tileSize, tileSize, TILES.treeBL * TILE_SRC, 0, TILE_SRC, TILE_SRC);
      blit(ctx, sheet, dx + tileSize, dy + tileSize, tileSize, tileSize, TILES.treeBR * TILE_SRC, 0, TILE_SRC, TILE_SRC);
    }
  }
  if (band === "evening" && !map.indoors) {
    ctx.fillStyle = "rgba(190, 90, 30, 0.16)";
    ctx.fillRect(0, 0, viewW, viewH);
  } else if (band === "night" && !map.indoors) {
    ctx.fillStyle = "rgba(6, 10, 28, 0.45)";
    ctx.fillRect(0, 0, viewW, viewH);
    ctx.fillStyle = "#e4ff7a";
    for (let i = 0; i < 14; i++) {
      const fx = (i * 83 + Math.floor(now * 18)) % Math.max(1, viewW);
      const fy = (i * 47 + Math.floor(now * 11)) % Math.max(1, viewH);
      ctx.fillRect(fx, fy, 2, 2);
    }
  }
  if (map.weather === "rain" && !map.indoors) {
    ctx.strokeStyle = "rgba(190, 220, 255, 0.45)";
    ctx.lineWidth = 1;
    for (let i = 0; i < 40; i++) {
      const fx = (i * 67 + Math.floor(now * 90)) % Math.max(1, viewW + 20) - 10;
      const fy = (i * 41 + Math.floor(now * 140)) % Math.max(1, viewH + 20) - 10;
      ctx.beginPath();
      ctx.moveTo(fx, fy);
      ctx.lineTo(fx - 4, fy + 10);
      ctx.stroke();
    }
  }
  return true;
}

export function drawProp(ctx, prop, cam, tileSize) {
  const img = getImage(`./assets/props/${prop.sprite}.png`);
  if (!img) return;
  const dw = prop.w * tileSize;
  const dh = dw * (img.height / img.width);
  const dx = prop.x * tileSize - cam.x;
  const bottom = (prop.y + prop.h) * tileSize - cam.y;
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(img, Math.round(dx), Math.round(bottom - dh), Math.round(dw), Math.round(dh));
}

export function drawBattleBg(ctx, w, h) {
  const band = timeBand();
  const img = getImage(`./assets/battle/field-${band}.png`);
  ctx.imageSmoothingEnabled = false;
  if (!img) {
    ctx.fillStyle = "#6aaa48";
    ctx.fillRect(0, 0, w, h);
    return;
  }
  const scale = Math.max(w / img.width, h / img.height);
  const dw = img.width * scale;
  const dh = img.height * scale;
  ctx.drawImage(img, (w - dw) / 2, (h - dh) / 2, dw, dh);
  if (band === "night") {
    const now = performance.now() / 1000;
    ctx.fillStyle = "#e8ff8a";
    for (let i = 0; i < 18; i++) {
      const fx = (i * 97 + Math.floor(now * 24 + i * 11)) % Math.max(1, w);
      const fy = (i * 53 + Math.floor(now * 15)) % Math.max(1, h);
      ctx.fillRect(fx, fy, 3, 3);
    }
  }
}

const recolorCache = new Map();

function hex(h) {
  const s = String(h || "#888888").replace("#", "");
  return [parseInt(s.slice(0, 2), 16) || 0, parseInt(s.slice(2, 4), 16) || 0, parseInt(s.slice(4, 6), 16) || 0];
}

function recolor(base, mask, key, colors) {
  if (!base || !mask || mask.width !== base.width) return base;
  const id = `${key}|${colors.hair}|${colors.skin}|${colors.eye}`;
  if (recolorCache.has(id)) return recolorCache.get(id);
  const canvas = document.createElement("canvas");
  canvas.width = base.width;
  canvas.height = base.height;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(base, 0, 0);
  const mc = document.createElement("canvas");
  mc.width = mask.width;
  mc.height = mask.height;
  mc.getContext("2d").drawImage(mask, 0, 0);
  const img = ctx.getImageData(0, 0, canvas.width, canvas.height);
  const md = mc.getContext("2d").getImageData(0, 0, mask.width, mask.height).data;
  const hair = hex(colors.hair);
  const skin = hex(colors.skin);
  const eye = hex(colors.eye);
  const data = img.data;
  for (let i = 0; i < data.length; i += 4) {
    if (data[i + 3] < 128) continue;
    const lum = (data[i] * 0.3 + data[i + 1] * 0.5 + data[i + 2] * 0.2) / 255;
    const scale = 0.5 + lum * 0.75;
    let tgt = null;
    if (md[i] > 140) tgt = hair;
    else if (md[i + 1] > 140) tgt = skin;
    else if (md[i + 2] > 140) tgt = eye;
    if (!tgt) continue;
    data[i] = Math.max(0, Math.min(255, tgt[0] * scale));
    data[i + 1] = Math.max(0, Math.min(255, tgt[1] * scale));
    data[i + 2] = Math.max(0, Math.min(255, tgt[2] * scale));
  }
  ctx.putImageData(img, 0, 0);
  recolorCache.set(id, canvas);
  return canvas;
}

export function castOf(person) {
  if (person.cast) return person.cast;
  if (person.clothes === "veste" || person.accessory === "beret" || person.look === "fille" || person.outfit === "jupe") return "heroine";
  return "hero";
}

export function drawPersonSprite(ctx, person, x, y) {
  const cast = castOf(person);
  const dir = ["down", "up", "left", "right"].includes(person.dir) ? person.dir : "down";
  const frame = Math.floor(Math.abs(person.frame || 0)) % 3;
  const base = getImage(`./assets/people/${cast}-${dir}-${frame}.png`) || getImage(`./assets/people/${cast}-down-0.png`);
  if (!base) return;
  const mask = getImage(`./assets/people/${cast}-${dir}-${frame}-mask.png`);
  const img = recolor(base, mask, `${cast}-${dir}-${frame}`, {
    hair: person.hair || "#1a3060",
    skin: person.skin || "#e8b48a",
    eye: person.eyes || "#2f5f8a",
  });
  const h = person.pixelHeight || 156;
  const w = Math.round(base.width * (h / base.height));
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(img, Math.round(x - w / 2), Math.round(y - h + 4), w, h);
}

/** Hautes herbes dessinées par-dessus les jambes, comme dans Rubis. */
export function drawGrassOverLegs(ctx, map, cam, tileSize, footX, footY) {
  const img = map.image && getImage(map.image);
  if (!img || !map.w || !map.h) return;
  const cellX = Math.floor(footX / tileSize);
  const cellY = Math.floor(footY / tileSize);
  let near = false;
  for (let y = cellY - 1; y <= cellY + 1 && !near; y++) {
    for (let x = cellX - 1; x <= cellX + 1; x++) {
      if (tileAt(map, x, y) === "t") { near = true; break; }
    }
  }
  if (!near || tileAt(map, cellX, cellY) !== "t") return;
  const srcW = img.width / map.w;
  const srcH = img.height / map.h;
  const cover = 0.72;
  const heroH = 156;
  const screenFootX = footX - cam.x;
  const screenFootY = footY - cam.y;
  ctx.save();
  ctx.beginPath();
  ctx.rect(
    screenFootX - heroH * 0.42,
    screenFootY - heroH * 0.5,
    heroH * 0.84,
    heroH * 0.52,
  );
  ctx.clip();
  ctx.imageSmoothingEnabled = false;
  for (let y = cellY - 1; y <= cellY + 1; y++) {
    for (let x = cellX - 1; x <= cellX + 1; x++) {
      if (tileAt(map, x, y) !== "t") continue;
      const cut = 1 - cover;
      ctx.drawImage(
        img,
        x * srcW,
        y * srcH + srcH * cut,
        srcW,
        srcH * cover,
        Math.round(x * tileSize - cam.x),
        Math.round(y * tileSize - cam.y + tileSize * cut),
        tileSize,
        Math.ceil(tileSize * cover),
      );
    }
  }
  const band = timeBand();
  if (!map.indoors && band === "evening") {
    ctx.fillStyle = "rgba(190, 90, 30, 0.18)";
    ctx.fillRect(screenFootX - heroH, screenFootY - heroH, heroH * 2, heroH);
  } else if (!map.indoors && band === "night") {
    ctx.fillStyle = "rgba(4, 8, 28, 0.62)";
    ctx.fillRect(screenFootX - heroH, screenFootY - heroH, heroH * 2, heroH);
  }
  ctx.restore();
}

export function drawCreatureSprite(ctx, source, opt = {}) {
  const id = typeof source === "string" ? source : (source.species || source.id);
  if (!id) return;
  const side = opt.side || "front";
  const img = getImage(`./assets/creatures/${id}-${side}.png`) || getImage(`./assets/creatures/${id}-front.png`);
  if (!img) return;
  const size = opt.size || 96;
  const left = Math.round((opt.x || 0) - size / 2 + (opt.lunge || 0));
  const top = Math.round((opt.y || 0) - size);
  ctx.save();
  ctx.imageSmoothingEnabled = false;
  if (opt.fainted) ctx.filter = "grayscale(1) brightness(0.72)";
  else if (opt.flash) ctx.filter = "brightness(2.6)";
  ctx.drawImage(img, left, top, size, size);
  ctx.filter = "none";
  if (opt.sparks) {
    ctx.fillStyle = opt.sparks;
    for (let i = 0; i < 6; i++) {
      ctx.fillRect(left + size * (0.3 + (i % 3) * 0.15), top + size * (0.35 + (i % 2) * 0.15), 3, 3);
    }
  }
  ctx.restore();
}
