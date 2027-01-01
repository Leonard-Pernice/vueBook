/**
 * The situation in the story at a position in a chapter: how it was at the start of
 * the chapter, plus every change up to and including that position.
 */
export function situationAt(chapter, position) {
  const things = {}
  for (const kind in chapter.initial) {
    things[kind] = new Map(chapter.initial[kind].map((thing) => [thing.id, thing]))
  }
  const passed = Object.keys(chapter.events).map(Number).filter((event) => event <= position).sort((a, b) => a - b)
  for (const event of passed) {
    for (const [kind, changes] of Object.entries(chapter.events[event])) {
      for (const thing of changes) things[kind].set(thing.id, thing)
    }
  }
  return Object.fromEntries(Object.entries(things).map(([kind, map]) => [kind, [...map.values()]]))
}

/** Only what belongs to one player. Before the player is introduced, `player` is undefined. */
export function playerSituation(situation, playerId) {
  const player = situation.players.find(({ id }) => id === playerId)
  const own = (kind) => situation[kind].filter((thing) => thing.player_id === playerId)
  const items = situation.items.filter((item) => item.character_id === player?.character_id)
  return {
    player,
    character: situation.characters.find(({ id }) => id === player?.character_id),
    stats: own('stats'),
    skills: own('skills'),
    quests: own('quests'),
    achievements: own('achievements'),
    relationships: own('relationships'),
    currencies: own('currencies'),
    inventory: items.filter((item) => item.in_inventory),
    equipment: items.filter((item) => item.is_equipped)
  }
}

export function statTotal(stat) {
  return Math.floor(stat.base + stat.increased + stat.trained)
}

/** Experience is stored as a share of a level: 0.125 is 12.50%. */
export function percent(exp) {
  return `${(exp * 100).toFixed(2)}%`
}

/** Quests and the logs count experience in points: one level is 10000. */
export function expPoints(exp) {
  return (exp * 10000).toFixed(2)
}

export function statPointsOnLevel(level) {
  return Math.round(level + Math.pow(Math.floor(level / 10), Math.log(level * 2)))
}

export function accumulatedStatPoints(level) {
  let total = 0
  for (let reached = 1; reached <= level; reached++) total += statPointsOnLevel(reached)
  return total
}
