<template>
  <HoverTooltip>
    <slot />
    <template #tooltip>
      <div class="text-center text-lg">{{ props.skill.name }}</div>
      <div class="flex justify-between gap-4 border-y my-1 py-1">
        <span>{{ props.skill.type }}</span>
        <span>Level: {{ props.skill.level }}</span>
        <span>{{ cost }}</span>
      </div>
      <div class="flex items-center gap-2">
        EXP:
        <div class="grow h-2 bg-gray-200">
          <div class="h-full bg-blue-600" :style="{ width: percent(props.skill.exp) }"></div>
        </div>
      </div>
      <p class="mt-1">{{ props.skill.description }}</p>
    </template>
  </HoverTooltip>
</template>

<script setup>
import { computed } from 'vue'
import HoverTooltip from '@/components/HoverTooltip.vue'
import { percent } from '@/help/story'

const props = defineProps({
  skill: { type: Object, required: true }
})
const cost = computed(() => {
  const unit = ['ap', 'mp', 'st'].find((unit) => props.skill[unit] !== 0)
  return unit ? `Cost: ${Math.abs(props.skill[unit])} ${unit.toUpperCase()}` : 'Cost: None'
})
</script>
