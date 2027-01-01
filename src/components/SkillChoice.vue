<template>
  <EventCard top="bg-lying-x" bottom="bg-lying-sun">
    <div class="border-b border-white py-2 mx-4">Choose a skill:</div>
    <ul class="p-2">
      <li
        v-for="option in choice.options"
        :key="option.name"
        class="border my-2 p-2"
        :class="option.name === choice.chosen ? 'border-green-400' : 'border-slate-600 opacity-60'"
      >
        <GlowText :content="option.name" />
        <p v-if="option.description" class="mt-1 text-sm">{{ option.description }}</p>
        <p v-if="option.name === choice.chosen" class="mt-1 text-sm text-green-400">Chosen</p>
      </li>
    </ul>
  </EventCard>
</template>

<script setup>
import { computed } from 'vue'
import EventCard from '@/components/EventCard.vue'
import GlowText from '@/components/GlowText.vue'

defineOptions({ inheritAttrs: false })
const props = defineProps({ p: { type: Object, required: true } })
const choice = computed(() => props.p.details)
</script>
