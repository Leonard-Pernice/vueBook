<template>
  <EventCard top="bg-lying-y" bottom="bg-lying-sun" width="w-[90%]">
    <div class="grid grid-cols-2 gap-2">
      <div class="col-span-2 p-2 text-xl"> <!-- first row spans both columns -->
        <GlowText :content="item.name" /></div>
      <div class="col-span-1 border-y px-2"><p>{{ item.type }}</p></div>
      <div class="col-span-1 border-y px-2"><p :class="RARITY_COLORS[item.rarity]">{{ item.rarity }}</p></div>
      <div class="col-span-2 border-y px-2 text-left"><p class="text-sm">{{ item.appearance }}</p></div>
      <div class="col-span-2 border-y px-2 text-left"><p class="text-sm">{{ item.details }}</p></div>
      <div class="col-span-1 border-y px-2"><p>Creator:</p></div>
      <div class="col-span-1 border-y px-2"><p>{{ item.creator }}</p></div>
      <div v-if="item.charge" class="col-span-1 border-y px-2"><p>Charge:</p></div>
      <div v-if="item.charge" class="col-span-1 border-y px-2">
        <div class="w-full border h-3 bg-gray-500">
          <div :style="{ width: item.charge + '%', height: '100%' }" class="bg-cyan-400"></div>
        </div>
      </div>
      <div class="col-span-1 border-y px-2"><p>Durability:</p></div>
      <div class="col-span-1 border-y px-2 flex items-center justify-center">
        <div class="w-full border h-3 bg-gray-500">
          <div :style="{ width: item.durability + '%', height: '100%' }" :class="durabilityColor"></div>
        </div>
      </div>
    </div>
  </EventCard>
</template>

<script setup>
import { computed } from 'vue'
import EventCard from '@/components/EventCard.vue'
import GlowText from '@/components/GlowText.vue'

const RARITY_COLORS = {
  Trash: 'text-gray-500',
  Common: 'text-white',
  Uncommon: 'text-lime-400',
  Rare: 'text-blue-500',
  Epic: 'text-violet-600',
  Legendary: 'text-amber-500',
  Myth: 'text-fuchsia-500',
  Artifact: 'text-yellow-200',
  World: 'text-slate-900'
}

defineOptions({ inheritAttrs: false })
const props = defineProps({ changes: { type: Object, required: true } })
const item = computed(() => props.changes.items[0])
const durabilityColor = computed(() => {
  if (item.value.durability > 80) return 'bg-green-500'
  return item.value.durability > 30 ? 'bg-orange-500' : 'bg-red-500'
})
</script>
