/** Combat à deux : deux compagnons du joueur contre deux adversaires, en même temps. */

import { getSpecies } from "../data/creatures.js";
import { getMove } from "../data/moves.js";
import { effectiveness, effectPhrase } from "../data/types.js";
import { calcDamage } from "../core/formulas.js";
import { creatureName, statsOf } from "../core/state.js";
import { drawCreature } from "../render/creature.js";
import { el, fitCanvas } from "../ui.js";
import { layoutBattle } from "../render/battle-layout.js";

function living(list) {
  return list.some((c) => c.currentHp > 0);
}

function firstLiving(list) {
  return list.find((c) => c.currentHp > 0) || null;
}

function strike(attacker, defender) {
  const move = attacker.moves.find((m) => m.pp > 0 && getMove(m.id).power > 0) || attacker.moves[0];
  const def = getMove(move.id);
  if (move.pp > 0) move.pp -= 1;
  if (!def.power) return { name: def.name, dmg: 0, phrase: "" };
  const a = statsOf(attacker);
  const d = statsOf(defender);
  const spec = def.category === "special";
  const stab = getSpecies(attacker.species).types.includes(def.type);
  const eff = effectiveness(def.type, getSpecies(defender.species).types);
  const dmg = calcDamage({
    level: attacker.level,
    power: def.power,
    atk: spec ? a.spa : a.atk,
    def: spec ? d.spd : d.def,
    stab,
    eff,
  });
  defender.currentHp = Math.max(0, defender.currentHp - dmg);
  return { name: def.name, dmg, phrase: effectPhrase(eff) };
}

function paint(canvas, creature, side) {
  const { ctx, w, h } = fitCanvas(canvas);
  ctx.clearRect(0, 0, w, h);
  if (!creature) return;
  drawCreature(ctx, creature.species, {
    x: w / 2,
    y: h * 0.99,
    size: Math.min(w, h) * 0.96,
    side,
    fainted: creature.currentHp <= 0,
  });
}

export async function runDuo(game, allies, foes) {
  const root = el("div", "battle-ui");
  const field = el("div", "battle-field");
  const slots = {
    mineA: el("canvas", "battle-sprite duo-slot mine-a"),
    mineB: el("canvas", "battle-sprite duo-slot mine-b"),
    foeA: el("canvas", "battle-sprite duo-slot foe-a"),
    foeB: el("canvas", "battle-sprite duo-slot foe-b"),
  };
  const panel = el("div", "battle-panel");
  field.append(slots.foeA, slots.foeB, slots.mineA, slots.mineB);
  root.append(field, panel);
  game.ui.append(root);
  const redraw = () => {
    layoutBattle(root);
    paint(slots.mineA, allies[0], "back");
    paint(slots.mineB, allies[1], "back");
    paint(slots.foeA, foes[0], "front");
    paint(slots.foeB, foes[1], "front");
  };
  game.battle = { time: 0, paint: redraw, allies, foes };
  game.mode = "battle";
  game.applyChrome();
  redraw();

  try {
    await game.say(null, "Combat à deux. Tes deux premiers compagnons se battent ensemble.");
    while (living(allies) && living(foes)) {
      const actor = firstLiving(allies);
      const target = firstLiving(foes);
      const choices = actor.moves.filter((m) => m.pp > 0).map((m) => {
        const def = getMove(m.id);
        return { id: m.id, label: def.name, detail: `${m.pp} PP` };
      });
      const moveId = await game.menu(`Que doit faire ${creatureName(actor)} ?`, choices, { host: panel, cancel: false, columns: 2, listClass: "battle-cmds" });
      const chosen = actor.moves.find((m) => m.id === moveId) || actor.moves[0];
      const hit = strike({ ...actor, moves: [chosen, ...actor.moves] }, target);
      await game.say(null, `${creatureName(actor)} utilise ${hit.name}. ${hit.phrase || ""}`.trim());
      redraw();
      if (!living(foes)) break;

      const partner = allies.find((c) => c !== actor && c.currentHp > 0);
      if (partner) {
        const foe = firstLiving(foes);
        const ph = strike(partner, foe);
        await game.say(null, `${creatureName(partner)} aide avec ${ph.name}. ${ph.phrase || ""}`.trim());
        redraw();
      }
      if (!living(foes)) break;

      for (const foe of foes) {
        if (foe.currentHp <= 0) continue;
        const victim = firstLiving(allies);
        if (!victim) break;
        const fh = strike(foe, victim);
        await game.say(null, `${creatureName(foe)} utilise ${fh.name}. ${fh.phrase || ""}`.trim());
        redraw();
      }
    }
    if (!living(allies)) {
      await game.say(null, "Tes deux compagnons sont K.O.");
      return "lose";
    }
    await game.say(null, "Les deux adversaires sont K.O. Vous gagnez le combat à deux !");
    return "win";
  } finally {
    root.remove();
    game.battle = null;
    if (game.mode === "battle") game.mode = "world";
    game.applyChrome();
  }
}
