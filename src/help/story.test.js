import assert from 'node:assert/strict'
import { test } from 'node:test'

import { accumulatedStatPoints, expPoints, percent, playerSituation, situationAt, statTotal } from './story.js'

const empty = () => ({
  characters: [], players: [], stats: [], skills: [], quests: [], items: [],
  achievements: [], relationships: [], currencies: []
})
const sword = { id: 1, character_id: 7, name: 'Sword' }
const chapter = {
  initial: {
    ...empty(),
    characters: [{ id: 7, name: 'John' }],
    players: [{ id: 1, character_id: 7, level: 0 }],
    stats: [{ id: 1, player_id: 1, bar: 50 }, { id: 2, player_id: 2, bar: 99 }]
  },
  events: {
    10: { stats: [{ id: 1, player_id: 1, bar: 20 }] },
    9: { stats: [{ id: 1, player_id: 1, bar: 30 }], items: [{ ...sword, in_inventory: true }] },
    30: { items: [{ ...sword, in_inventory: false }], quests: [{ id: 5, player_id: 1 }] }
  }
}
const at = (position) => playerSituation(situationAt(chapter, position), 1)

test('changes apply in reading order', () => {
  assert.equal(at(0).stats[0].bar, 50)
  assert.equal(at(9).stats[0].bar, 30)
  assert.equal(at(10).stats[0].bar, 20)
})

test('scrolling back restores the earlier situation', () => {
  at(30)
  assert.deepEqual(at(0).quests, [])
  assert.equal(at(0).stats[0].bar, 50)
})

test('items leave the inventory', () => {
  assert.equal(at(9).inventory.length, 1)
  assert.equal(at(30).inventory.length, 0)
})

test('other players are left out', () => {
  assert.deepEqual(at(30).stats.map(({ id }) => id), [1])
})

test('a player who was not introduced yet', () => {
  const situation = playerSituation(situationAt({ initial: empty(), events: {} }, 5), 1)
  assert.equal(situation.player, undefined)
  assert.deepEqual(situation.inventory, [])
})

test('numbers', () => {
  assert.equal(percent(0.125), '12.50%')
  assert.equal(expPoints(0.6), '6000.00')
  assert.equal(statTotal({ base: 5, increased: 1, trained: 0.9 }), 6)
  assert.deepEqual([0, 1, 2].map(accumulatedStatPoints), [0, 1, 3])
})
