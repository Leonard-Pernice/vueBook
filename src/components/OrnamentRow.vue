<template>
  <div class="flex justify-center">
    <div v-for="(image, i) in images" :key="i" class="relative inline-block w-full" :class="props.height">
      <div class="absolute block -inset-x-14 -inset-y-8 bg-center" :class="image"></div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  // a background image class from tailwind.config.js
  center: { type: String, required: true },
  height: { type: String, default: 'h-14' },
  single: Boolean
})

const SIDE = 'bg-lying-s bg-repeat-x'
const images = computed(() => {
  const center = `${props.center} bg-no-repeat`
  return props.single ? [center] : [SIDE, center, SIDE]
})
</script>
