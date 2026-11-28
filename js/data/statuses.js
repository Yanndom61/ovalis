/**
 * Les 8 problèmes d'état. Le champ creature.status contient l'un de ces id, ou null.
 * creature.statusTurns sert au sommeil (tours restants).
 */

export const STATUS_ORDER = [
  "burn", "poison", "paralysis", "sleep", "freeze", "confusion", "fear", "charm",
];

export const STATUSES = {
  burn: { id: "burn", name: "Brûlure", chip: true },
  poison: { id: "poison", name: "Poison", chip: true },
  paralysis: { id: "paralysis", name: "Paralysie", skipChance: 0.25 },
  sleep: { id: "sleep", name: "Sommeil", timed: true },
  freeze: { id: "freeze", name: "Gel", thaw: 0.2 },
  confusion: { id: "confusion", name: "Confusion", selfHit: 0.33 },
  fear: { id: "fear", name: "Peur", skipOnce: true },
  charm: { id: "charm", name: "Charme", skipChance: 0.5 },
};

export function statusName(id) {
  return STATUSES[id]?.name || "";
}
