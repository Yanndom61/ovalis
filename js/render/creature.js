/**
 * Dessin des créatures.
 * Toutes passent par le même pipeline de sprites (voir docs/STYLE-CREATURES.md).
 * mixParts reste disponible pour une fusion qui mélangera les parties plus tard.
 */

import { drawCreatureSprite } from "./sprites.js";

export function drawCreature(ctx, source, opt = {}) {
  const id = typeof source === "string" ? source : source?.id || source?.species;
  drawCreatureSprite(ctx, id, opt);
}

/** Mélange simple de deux modèles, partie par partie. Réservé aux fusions futures. */
export function mixParts(a, b, pick) {
  const keys = ["body", "head", "ears", "tail", "wings", "pattern"];
  const parts = {};
  for (const k of keys) parts[k] = pick[k] === "b" ? b.parts[k] : a.parts[k];
  const extras = [...new Set([...(a.parts.extras || []), ...(b.parts.extras || [])])].slice(0, 3);
  parts.extras = extras;
  const palette = {};
  for (const key of Object.keys(a.palette)) {
    palette[key] = pick.palette === "b" ? b.palette[key] : a.palette[key];
  }
  return { parts, palette };
}
