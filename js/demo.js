/**
 * Essai jouable (fichier ovalis-test.html).
 * L'ordre est fixe : leçon de Séléné, starter, route, sauvage, rival,
 * duo, raid, tournoi, fusion, puis éclosion.
 */

import { createCreature, creatureName, fuseCreatures, giveItem, healParty, receiveCreature, statsOf } from "./core/state.js";
import { getSpecies } from "./data/creatures.js";
import { chooseStarter } from "./scenes/menus.js";
import { runDuo } from "./scenes/duo.js";
import { drawCreature } from "./render/creature.js";
import { drawPerson } from "./render/actors.js";
import { el, fitCanvas } from "./ui.js";

const NEXT = {
  wild: "rival",
  rival: "duo",
  duo: "raid",
  raid: "tourney",
  tourney: "fusion",
  fusion: "done",
};

export async function essaiIntro(game) {
  const name = game.state.hero.name;
  await game.say("Professeure Astralis", `Bonjour ${name}. Je suis Séléné Astralis. Ici, au laboratoire de Valclair, je t'explique tout avant le départ.`);
  await game.say("Professeure Astralis", "Pour marcher, pose le pouce gauche sur l'écran. Le joystick est invisible. Tu avances case par case. Les hautes herbes, plus foncées, cachent des compagnons sauvages.");
  await game.say("Professeure Astralis", "Le bouton A, en bas à droite, sert à parler, lire une pancarte et confirmer. Le bouton B, au-dessus à gauche, ouvre le menu : équipe, sac, sauvegarde.");
  await game.say("Professeure Astralis", "Un combat se joue au tour par tour. Tu choisis une attaque, un objet, un autre compagnon, ou la fuite quand l'adversaire est sauvage.");
  await game.say("Professeure Astralis", "La capture se fait avec une Ovalune, dans le sac, pendant le combat. Elle marche mieux si le compagnon est fatigué. S'il te rejoint, il entre dans ton équipe de six.");
  await game.say("Professeure Astralis", "La fusion : plus tard, tu choisiras deux compagnons. Solarix et Grounin donnent Solagrou. Solarix et Pétaline donnent Solaline. Les autres paires gardent le dessin du premier, en attendant.");
  await game.say("Professeure Astralis", "Les œufs éclosent en marchant. Je vais t'en confier un. Compte tes pas : il bougera, puis tu verras l'éclosion.");
  const id = await chooseStarter(game);
  const creature = createCreature(id, 5);
  receiveCreature(game.state, creature);
  game.state.flags.gotStarter = id;
  await game.say("Professeure Astralis", `${creatureName(creature)} a l'air ravi de te suivre !`);
  giveItem(game.state, "ovalune", 8);
  giveItem(game.state, "goutte", 5);
  await game.say("Professeure Astralis", "Voici des Ovalunes et des Gouttes vives. Une Goutte rend 30 PV.");
  game.state.egg = {
    name: "Œuf clair",
    steps: 0,
    need: 24,
    species: "mouettine",
    hatched: false,
    ready: false,
  };
  game.state.eggs = [game.state.egg];
  await game.say("Professeure Astralis", "Tiens, un Œuf clair. Garde-le sur toi. Il éclora après assez de pas.");
  await game.say("Professeure Astralis", "Sors par le sud. Le Sentier des Roseaux t'attend : herbes, un rival, un combat à deux, un raid, un petit tournoi, puis la fusion.");
  await game.say("Professeure Astralis", `Bonne route, ${name}.`);
}

export function noteStep(game) {
  const state = game.state;
  if (!state?.flags?.essai) return;
  state.steps = (state.steps || 0) + 1;
  const egg = state.egg;
  if (egg && !egg.hatched) {
    egg.steps += 1;
    if (egg.steps >= egg.need) egg.ready = true;
    if (egg.steps % 6 === 0) game.toast(`Œuf : ${Math.min(egg.steps, egg.need)}/${egg.need} pas`);
  }
  if (game.demoBusy || game.inBattle) return;
  if (state.pos.map !== "sentier") return;
  const phase = state.flags.demoPhase || "wild";
  if (phase === "done") {
    if (egg?.ready && !egg.hatched) begin(game, () => hatchScene(game));
    return;
  }
  state.flags.demoWalk = (state.flags.demoWalk || 0) + 1;
  const onGrass = game.world?.map && game.world.map.tiles[game.world.y]?.[game.world.x] === "t";
  const ready = phase === "wild" ? (state.flags.demoWalk >= 5 || onGrass) : state.flags.demoWalk >= 4;
  if (!ready) return;
  state.flags.demoWalk = 0;
  begin(game, () => runDemoPhase(game));
}

function begin(game, job) {
  game.demoBusy = true;
  game.world.locked = true;
  job().finally(() => {
    game.demoBusy = false;
    if (game.world) game.world.locked = false;
  });
}

async function runDemoPhase(game) {
  const phase = game.state.flags.demoPhase || "wild";
  let ok = false;
  if (phase === "wild") ok = await demoWild(game);
  else if (phase === "rival") ok = await demoRival(game);
  else if (phase === "duo") ok = await demoDuo(game);
  else if (phase === "raid") ok = await demoRaid(game);
  else if (phase === "tourney") ok = await demoTourney(game);
  else if (phase === "fusion") ok = await demoFusion(game);
  if (!ok) return;
  game.state.flags.demoPhase = NEXT[phase] || "done";
  if (game.state.flags.demoPhase === "done" && game.state.egg?.ready && !game.state.egg.hatched) {
    await hatchScene(game);
  } else if (game.state.flags.demoPhase === "done") {
    await game.say("Professeure Astralis", "L'œuf n'est pas encore prêt. Continue de marcher sur le sentier.");
  }
  game.save();
}

async function demoWild(game) {
  await game.say(null, "Les hautes herbes bougent. Un compagnon sauvage en sort. Tu peux lancer une Ovalune.");
  const foe = createCreature("grounin", 3);
  foe.currentHp = Math.max(1, Math.floor(statsOf(foe).hp * 0.45));
  const result = await game.startWild(foe);
  if (!result || result.result === "flee" || result.result === "lose" || result.result === "busy") return false;
  return true;
}

async function demoRival(game) {
  await showPortrait(game, {
    cast: "rival",
    hair: "#f7f7fb",
    skin: "#f3d2b4",
    eyes: "#6a3e96",
    who: "Axel Valcor",
    text: "Un jeune homme aux cheveux blancs en pics, manteau noir et écharpe violette, te barre la route.",
  });
  return trainerFight(game, {
    id: "axel-valcor",
    name: "Axel Valcor",
    reward: 300,
    party: [
      { species: "piquorin", level: 5 },
      { species: "lampyrin", level: 5 },
    ],
  });
}

async function demoDuo(game) {
  healParty(game.state);
  if (game.state.party.filter((c) => c.currentHp > 0).length < 2) {
    const gift = createCreature("petaline", 5);
    receiveCreature(game.state, gift);
    await game.say("Professeure Astralis", `${creatureName(gift)} arrive pour le combat à deux. Il te faut deux compagnons.`);
  }
  const allies = game.state.party.filter((c) => c.currentHp > 0).slice(0, 2);
  const foes = [createCreature("taupion", 4), createCreature("mouettine", 4)];
  const result = await runDuo(game, allies, foes);
  if (result !== "win") {
    await game.whiteout();
    return false;
  }
  return true;
}

async function demoRaid(game) {
  await game.say(null, "Le ciel se couvre. Une créature géante descend sur le sentier. C'est un raid.");
  return trainerFight(game, {
    id: "raid-brume",
    name: "La bête de brume",
    reward: 500,
    party: [{ species: "rocadon", level: 6 }],
  }, { giant: true });
}

async function demoTourney(game) {
  await game.say(null, "Un petit tournoi commence. Trois combats, l'un après l'autre.");
  const rounds = [
    { id: "tour-lina", name: "Lina", reward: 150, party: [{ species: "mouettine", level: 5 }] },
    { id: "tour-noam", name: "Noam", reward: 180, party: [{ species: "taupion", level: 6 }] },
    { id: "tour-camille", name: "Camille", reward: 220, party: [{ species: "rocadon", level: 6 }] },
  ];
  for (const trainer of rounds) {
    const ok = await trainerFight(game, trainer);
    if (!ok) return false;
    await game.say(null, `${trainer.name} s'incline.`);
  }
  await game.say(null, "Le tournoi est fini. Tu l'emportes.");
  return true;
}

async function demoFusion(game) {
  healParty(game.state);
  if (game.state.party.length < 2) {
    receiveCreature(game.state, createCreature("lampyrin", 5));
    await game.say(null, "Un second compagnon te rejoint, pour que tu puisses fusionner.");
  }
  await game.say("Professeure Astralis", "Choisis librement deux compagnons. Solagrou et Solaline ont leur propre dessin. Les autres paires gardent le dessin du premier parent.");
  const firstId = await game.menu("Premier compagnon à fusionner", partyItems(game), { cancel: false });
  const secondId = await game.menu("Second compagnon à fusionner", partyItems(game, firstId), { cancel: false });
  const party = game.state.party;
  const a = party.find((c) => c.uid === firstId);
  const b = party.find((c) => c.uid === secondId);
  if (!a || !b) return false;
  const child = fuseCreatures(a, b);
  game.state.party = party.filter((c) => c.uid !== a.uid && c.uid !== b.uid);
  receiveCreature(game.state, child);
  await showFusion(game, child, a, b);
  return true;
}

function partyItems(game, skip) {
  return game.state.party.filter((c) => c.uid !== skip).map((c) => ({
    id: c.uid,
    label: creatureName(c),
    detail: getSpecies(c.species).name,
  }));
}

async function trainerFight(game, trainer, extra) {
  if (game.state.flags.trainers[trainer.id]) return true;
  healParty(game.state);
  const result = await game.startTrainer(trainer, extra);
  return result?.result === "win";
}

async function showPortrait(game, info) {
  const card = el("div", "screen");
  card.style.alignItems = "flex-start";
  const canvas = el("canvas", "fusion-card");
  canvas.style.width = "220px";
  canvas.style.height = "240px";
  canvas.style.background = "#fff6e8";
  card.append(canvas);
  game.ui.append(card);
  await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)));
  const { ctx, w, h } = fitCanvas(canvas);
  ctx.fillStyle = "#d7ecff";
  ctx.fillRect(0, 0, w, h);
  drawPerson(ctx, {
    cast: info.cast,
    dir: "down",
    hair: info.hair,
    skin: info.skin,
    eyes: info.eyes,
    frame: 0,
    pixelHeight: Math.round(h * 0.78),
  }, w / 2, h * 0.92);
  await game.say(info.who, info.text);
  card.remove();
}

async function showFusion(game, child, a, b) {
  const card = el("div", "screen");
  card.style.alignItems = "flex-start";
  card.style.justifyContent = "center";
  const box = el("div", "panel fusion-card");
  box.append(el("h2", null, creatureName(child)));
  box.append(el("p", null, `Fusion de ${creatureName(a)} et ${creatureName(b)}.`));
  const canvas = el("canvas");
  box.append(canvas);
  card.append(box);
  game.ui.append(card);
  const draw = () => {
    const { ctx, w, h } = fitCanvas(canvas);
    ctx.fillStyle = "#d5ecff";
    ctx.fillRect(0, 0, w, h);
    drawCreature(ctx, child.species, { x: w * 0.4, y: h * 0.96, size: h * 0.92, side: "front" });
    drawCreature(ctx, a.species, { x: w * 0.78, y: h * 0.42, size: h * 0.28, side: "front" });
    drawCreature(ctx, b.species, { x: w * 0.9, y: h * 0.42, size: h * 0.28, side: "front" });
    ctx.fillStyle = "#1b140c";
    ctx.font = "700 22px Atkinson Hyperlegible, sans-serif";
    ctx.fillText("Parents", w * 0.7, 28);
  };
  requestAnimationFrame(draw);
  await game.say(null, `${creatureName(child)} est né de la fusion. Le grand dessin est le sien. Les deux petits rappellent ses parents.`);
  card.remove();
}

async function hatchScene(game) {
  const egg = game.state.egg;
  if (!egg || egg.hatched) return;
  const baby = createCreature(egg.species, 1, { nickname: "Brumette" });
  egg.hatched = true;
  const spot = receiveCreature(game.state, baby);
  const card = el("div", "screen");
  card.style.alignItems = "flex-start";
  card.style.justifyContent = "center";
  const box = el("div", "panel fusion-card");
  box.append(el("h2", null, "L'œuf éclot"));
  const canvas = el("canvas");
  box.append(canvas);
  card.append(box);
  game.ui.append(card);
  const paint = (born) => {
    const { ctx, w, h } = fitCanvas(canvas);
    ctx.fillStyle = "#efe4c8";
    ctx.fillRect(0, 0, w, h);
    if (!born) {
      ctx.fillStyle = "#f4f7fb";
      ctx.beginPath();
      ctx.ellipse(w / 2, h * 0.62, w * 0.12, h * 0.22, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.lineWidth = 4;
      ctx.strokeStyle = "#2a100c";
      ctx.stroke();
      return;
    }
    drawCreature(ctx, baby.species, { x: w / 2, y: h * 0.9, size: h * 0.78, side: "front" });
  };
  requestAnimationFrame(() => paint(false));
  await game.say(null, "L'Œuf clair tremble…");
  paint(true);
  const where = spot.where === "equipe" ? "Il rejoint ton équipe." : `Il est rangé dans ${spot.box}.`;
  await game.say(null, `Brumette sort de la coquille. ${where}`);
  card.remove();
  game.save();
}
