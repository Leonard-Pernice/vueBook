<template>
  <MenuPanel>
    <p v-if="!player" class="text-center">Nobody has been introduced yet.</p>
    <div v-else class="mx-6">
      <div class="text-center mt-4 text-[1rem] md:text-[1.5rem]"><GlowText :content="nameAndTitle" /></div>
      <div class="text-center text-xs"><GlowText :content="levelAndJob" /></div>
      <div class="text-center text-xl my-3"><GlowText :content="`Power: ${power}`" /></div>
      <div class="border grid grid-cols-4 m-1 p-1 text-center text-xs">
        <div class="border-y-2 py-1 flex flex-row items-center gap-4 col-span-4">
          <div class="text-lg whitespace-nowrap"><GlowText :content="`Level: ${player.level}`" /></div>
          <div class="whitespace-nowrap"><GlowText :content="`Experience: ${player.exp.toFixed(4)}%`" /></div>
          <div class="grow h-4 bg-gray-200"><div class="h-full bg-blue-600" :style="{ width: percent(player.exp) }"></div></div>
        </div>
        <div v-for="(detail, i) in [player.type, character.species, character.gender, character.age]" :key="i" class="border-b-2 py-1 h-6">
          {{ detail }}
        </div>
      </div>
      <div v-for="stat in stats" :key="stat.id" class="m-1 border grid grid-cols-4 lg:grid-cols-9 text-xs">
        <StatTooltip :stat="stat">
          <div class="pt-1 h-6 text-center hover:bg-blue-900" tabindex="0">{{ stat.name }}</div>
        </StatTooltip>
        <div class="p-0.5 h-6 col-span-3">
          <div class="relative h-full bg-slate-800">
            <div class="absolute left-0 h-full border border-blue-300" :style="barStyle(stat)"></div>
            <div class="absolute top-[10%] left-2">{{ stat.bar }}</div>
          </div>
        </div>
        <div class="h-6 text-center">{{ statTotal(stat) }}</div>
        <div class="px-0.5 pb-0.5 h-6 col-span-3 lg:col-span-4 grid grid-cols-10">
          <div v-for="tile in 10" :key="tile" class="border-blue-900 border" :class="{ 'bg-[#4169E1]': statTotal(stat) / maximum(stat) >= tile / 10 }"></div>
        </div>
      </div>
      <div class="text-center text-sm"><GlowText :content="`Unspent Statpoints: ${remainingStatPoints}`" /></div>
    </div>
  </MenuPanel>
</template>

<script setup>
import { computed } from 'vue'
import GlowText from '@/components/GlowText.vue'
import MenuPanel from '@/components/MenuPanel.vue'
import StatTooltip from '@/components/StatTooltip.vue'
import statMultipliers from '@/help/statMulti.json'
import { statAbbreviations } from '@/help/statNames'
import { accumulatedStatPoints, percent, statTotal } from '@/help/story'
import { useChapterStore } from '@/store/chapter'

const COLORS = { Vitality: 'red', Strength: '#5c0da6', Agility: '#02edd6', Spirit: 'blue', Momentum: 'green', Charisma: 'pink' }

const chapterStore = useChapterStore()
const player = computed(() => chapterStore.current.player)
const character = computed(() => chapterStore.current.character)
const stats = computed(() => chapterStore.current.stats)

// The files use "-" for "none". Titles such as "the Brave" follow the name, others come first.
const filled = (value) => (value === '-' ? '' : value)
const nameAndTitle = computed(() => {
  const { name, title } = player.value
  if (!filled(title)) return name
  return /^the\b/i.test(title) ? `${name} ${title}` : `${title} ${name}`
})
const levelAndJob = computed(() => `Level ${player.value.level} ${filled(player.value.job)}`.trim())
const power = computed(() => stats.value.reduce((sum, stat) => sum + statTotal(stat), 0))
const remainingStatPoints = computed(
  () => accumulatedStatPoints(player.value.level) - stats.value.reduce((sum, stat) => sum + stat.increased, 0)
)

function barStyle(stat) {
  const total = statTotal(stat)
  return { width: total > 0 ? `${(stat.bar / total) * 100}%` : '0', backgroundColor: COLORS[stat.name] ?? 'gray' }
}

/** How high a stat can get at this level. Depends on species and gender. */
function maximum(stat) {
  const multipliers = statMultipliers[character.value.species.toLowerCase()]?.[character.value.gender.toLowerCase()]
  const own = multipliers?.[statAbbreviations[stat.name]] ?? 1
  const points = Math.max(accumulatedStatPoints(player.value.level), 1)
  return (points / 2) * (multipliers?.baseMult ?? 1) * own + stat.base
}
</script>
