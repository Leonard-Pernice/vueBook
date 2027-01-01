<template>
  <EventCard top="bg-lying-y" bottom="bg-lying-knife">
    <div class="text-xl border-b border-white mx-4">Achievement:</div>
    <div class="my-4"><GlowText :content="achievement.name" /></div>
    <div class="border-y border-white my-2 px-2">{{ achievement.description }}</div>
    <div class="my-4"><GlowText :content="`EXP Reward: ${percent(achievement.exp)}`" /></div>
    <div v-if="achievement.reward && achievement.reward !== 'Insert Reward here!'">
      <div class="pt-2 border-t border-white">Additional Reward:</div>
      <div class="mt-4 mb-6"><GlowText :content="achievement.reward" /></div>
    </div>
  </EventCard>
</template>

<script setup>
import { computed } from 'vue'
import EventCard from '@/components/EventCard.vue'
import GlowText from '@/components/GlowText.vue'
import { percent } from '@/help/story'

defineOptions({ inheritAttrs: false })
const props = defineProps({ changes: { type: Object, required: true } })
const achievement = computed(() => props.changes.achievements[0])
</script>
