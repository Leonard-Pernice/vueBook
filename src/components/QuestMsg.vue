<template>
  <EventCard top="bg-lying-x" bottom="bg-lying-sun">
    <div class="text-l border-b border-white pt-2 mx-4">{{ TITLES[quest.status] }}</div>
    <div class="my-4 text-xl py-2"><GlowText :content="quest.name" /></div>
    <div class="border-y border-white my-2 p-2">
      {{ quest.description }}
      <div v-if="quest.optional_description" class="pt-2 mb-2"><em>Optional Objective:</em><br />{{ quest.optional_description }}</div>
      <hr />
      <div class="mt-1">Tier: {{ quest.tier }}</div>
      <div>Difficulty: {{ quest.difficulty }}</div>
    </div>
    <div class="p-2">
      Rewards:
      <div class="my-4 border-y h-10"><GlowText :content="`EXP: ${expPoints(quest.exp)}%`" /></div>
      <div v-if="quest.reward" class="mt-4 pt-2 mb-6"><GlowText :content="quest.reward" /></div>
      <div v-if="quest.optional_reward">
        <div class="pt-2">Optional reward:</div>
        <div class="mt-4 mb-6"><GlowText :content="quest.optional_reward" /></div>
      </div>
    </div>
  </EventCard>
</template>

<script setup>
import { computed } from 'vue'
import EventCard from '@/components/EventCard.vue'
import GlowText from '@/components/GlowText.vue'
import { expPoints } from '@/help/story'

const TITLES = { Unlocked: 'New Quest unlocked:', Ongoing: 'Quest updated:', Completed: 'Quest completed!' }

defineOptions({ inheritAttrs: false })
const props = defineProps({ changes: { type: Object, required: true } })
const quest = computed(() => props.changes.quests[0])
</script>
