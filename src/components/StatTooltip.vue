<template>
  <HoverTooltip>
    <slot />
    <template #tooltip>
      {{ props.stat.name }}
      <div class="grid grid-cols-2 border border-white w-auto text-xs">
        <template v-for="[label, value] in rows" :key="label">
          <div class="p-1 border-b border-white">{{ label }}</div>
          <div class="p-1 border-b border-white text-center">{{ value }}</div>
        </template>
      </div>
    </template>
  </HoverTooltip>
</template>

<script setup>
import { computed } from 'vue'
import HoverTooltip from '@/components/HoverTooltip.vue'
import { statTotal } from '@/help/story'

const props = defineProps({
  stat: { type: Object, required: true }
})
const rows = computed(() => [
  ['Total:', statTotal(props.stat)],
  ['Base value at creation:', props.stat.base],
  ['Increased via Statpoints:', props.stat.increased],
  ['Manually trained:', props.stat.trained.toFixed(2)]
])
</script>
