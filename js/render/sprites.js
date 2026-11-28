/** Sprites pixel : même taille, agrandis sans flou. */

import { SPECIES_ORDER } from "../data/creatures.js";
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
  grass: 0, grass2: 1, path: 2, tall: 4, flowers: 5, water: 6, water2: 7,
  floor: 8, floor2: 9, wall: 10, window: 11, table: 12, shelf: 13, door: 14,
  bed: 15, fence: 16, fencePost: 17, sign: 18, roofRed: 19, roofBlue: 20,
};

export async function loadAllAssets() {
  const paths = ["./assets/tiles/tileset.png"];
  for (const name of PROPS) paths.push(`./assets/props/${name}.png`);
  for (const id of SPECIES_ORDER) {
    paths.push(`./assets/creatures/${id}-front.png`, `./assets/creatures/${id}-back.png`);
  }
  for (const cast of CASTS) {
    for (const dir of DIRS) {
      paths.push(`./assets/people/${cast}-${dir}-0.png`, `./assets/people/${cast}-${dir}-1.png`, `./assets/people/${cast}-${dir}-mask.png`);
    }
  }
  for (const band of BANDS) paths.push(`./assets/battle/field-${band}.png`);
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

function tileIndex(code, x, y, now = 0, indoors = false) {
  const h = (x * 3 + y) % 2;
  switch (code) {
    case ",": return TILES.flowers;
    case "p": return TILES.path;
    case "t": return TILES.tall;
    case "w": return Math.floor(now * 2) % 2 ? TILES.water2 : TILES.water;
    case "=": return h ? TILES.fencePost : TILES.fence;
    case "s": return TILES.sign;
    case "n": return TILES.window;
    case "d": return TILES.door;
    case "c": return TILES.table;
    case "k": return TILES.shelf;
    case "m": return TILES.bed;
    case "f": return h ? TILES.floor2 : TILES.floor;
    case "b":
    case "L": return indoors ? TILES.wall : TILES.wall;
    case "r": return TILES.roofRed;
    case "R": return TILES.roofBlue;
    case "#":
    case "o": return indoors ? TILES.floor : (h ? TILES.grass2 : TILES.grass);
    default: return indoors ? (h ? TILES.floor2 : TILES.floor) : (h ? TILES.grass2 : TILES.grass);
  }
}

export function drawWorld(ctx, map, cam, viewW, viewH, tileSize, now) {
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
      const index = tileIndex(map.tiles[y][x], x, y, now, map.indoors);
      blit(ctx, sheet, x * tileSize - cam.x, y * tileSize - cam.y, tileSize, tileSize, index * TILE_SRC, 0, TILE_SRC, TILE_SRC);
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
  const frame = Math.floor(Math.abs(person.frame || 0)) % 2;
  const base = getImage(`./assets/people/${cast}-${dir}-${frame}.png`) || getImage(`./assets/people/${cast}-down-0.png`);
  if (!base) return;
  const mask = getImage(`./assets/people/${cast}-${dir}-mask.png`);
  const img = recolor(base, mask, `${cast}-${dir}-${frame}`, {
    hair: person.hair || "#1a3060",
    skin: person.skin || "#e8b48a",
    eye: person.eyes || "#2f5f8a",
  });
  const h = person.pixelHeight || 46;
  const w = Math.round(base.width * (h / base.height));
  ctx.imageSmoothingEnabled = false;
  ctx.drawImage(img, Math.round(x - w / 2), Math.round(y - h + 6), w, h);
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
