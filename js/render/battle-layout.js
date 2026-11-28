/** Place créatures et cartes dans la zone de combat, sans qu'une carte cache un sprite. */

function box(el) {
  const r = el.getBoundingClientRect();
  return { x: r.left, y: r.top, r: r.right, b: r.bottom, w: r.width, h: r.height };
}

function overlaps(a, b) {
  if (a.w < 4 || a.h < 4 || b.w < 4 || b.h < 4) return false;
  return a.x < b.r - 1 && a.r > b.x + 1 && a.y < b.b - 1 && a.b > b.y + 1;
}

export function layoutBattle(root) {
  const field = root?.querySelector?.(".battle-field");
  if (!field) return [];
  const width = field.clientWidth;
  const height = field.clientHeight;
  if (width < 40 || height < 40) return [];

  const cardW = Math.round(Math.min(width * 0.26, 220));
  const foe = field.querySelector(".battle-sprite.foe");
  const mine = field.querySelector(".battle-sprite.mine");
  const foePlate = field.querySelector(".plate.foe");
  const myPlate = field.querySelector(".plate.mine");

  const buttonGap = 156;
  if (foe) {
    const giant = foe.classList.contains("giant");
    const foeH = Math.round(height * (giant ? 0.62 : 0.5));
    place(foe, {
      width: Math.round(width * (giant ? 0.34 : 0.28)),
      height: foeH,
      right: Math.round(width * 0.04),
      bottom: Math.round(height * 0.3),
    });
  }
  if (mine) {
    place(mine, {
      width: Math.round(width * 0.3),
      height: Math.round(height * 0.52),
      left: Math.round(width * 0.03),
      bottom: 0,
    });
  }
  for (const slot of field.querySelectorAll(".duo-slot")) {
    slot.style.position = "absolute";
  }
  if (foePlate) {
    place(foePlate, { width: cardW, top: 4, left: 4 });
  }
  if (myPlate) {
    place(myPlate, { width: cardW, right: buttonGap, bottom: 4 });
  }

  if (foe && myPlate) {
    const plateH = myPlate.getBoundingClientRect().height || 64;
    const lifted = Math.max(parseFloat(foe.style.bottom) || 0, Math.ceil(plateH + 12));
    foe.style.bottom = `${lifted}px`;
    const maxH = Math.max(72, height - lifted - 6);
    if (parseFloat(foe.style.height) > maxH) foe.style.height = `${maxH}px`;
  }
  for (let pass = 0; pass < 4; pass++) {
    const hits = overlapsIn(field);
    if (!hits.length) break;
    for (const hit of hits) {
      if (hit.sprite.classList.contains("foe")) {
        const bottom = parseFloat(hit.sprite.style.bottom) || 0;
        hit.sprite.style.bottom = `${bottom + 8}px`;
        shrink(hit.sprite, "height", 0.92);
      } else {
        shrink(hit.sprite, "height", 0.9);
      }
    }
  }

  const left = overlapsIn(field);
  if (left.length && (globalThis.OVALIS_TEST || /(?:\?|&)dev\b/.test(location.search))) {
    console.warn("Ovalis: une carte de combat recouvre un sprite.", left.map((hit) => hit.sprite.className));
  }
  return left;
}

function place(el, box) {
  el.style.position = "absolute";
  el.style.width = box.width != null ? `${box.width}px` : el.style.width;
  el.style.height = box.height != null ? `${box.height}px` : el.style.height;
  for (const edge of ["top", "right", "bottom", "left"]) {
    el.style[edge] = box[edge] != null ? `${box[edge]}px` : "auto";
  }
}

function shrink(el, prop, factor) {
  const current = parseFloat(el.style[prop]) || el.getBoundingClientRect()[prop === "height" ? "height" : "width"];
  el.style[prop] = `${Math.max(48, Math.round(current * factor))}px`;
}

function overlapsIn(field) {
  const sprites = [...field.querySelectorAll(".battle-sprite")];
  const plates = [...field.querySelectorAll(".plate")];
  const hits = [];
  for (const plate of plates) {
    const plateBox = box(plate);
    for (const sprite of sprites) {
      const spriteBox = box(sprite);
      if (overlaps(plateBox, spriteBox)) hits.push({ plate, sprite });
    }
  }
  return hits;
}
