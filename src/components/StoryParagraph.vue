<template>
  <p v-if="props.p.kind === 'text'" class="text-justify py-1 px-4 text-sm indent-3 leading-6 text-yellow-50">{{ props.p.text }}</p>
  <component :is="CARDS[props.p.kind]" v-else-if="props.p.kind in CARDS" :p="props.p" :changes="props.changes" />
</template>

<script setup>
import AchievementMsg from '@/components/AchievementMsg.vue'
import ItemMsg from '@/components/ItemMsg.vue'
import KillMsg from '@/components/KillMsg.vue'
import LevelUp from '@/components/LevelUp.vue'
import QuestMsg from '@/components/QuestMsg.vue'
import SkillChoice from '@/components/SkillChoice.vue'

// Every other kind changes the situation without showing anything.
const CARDS = { monster: KillMsg, levelup: LevelUp, achievement: AchievementMsg, quest: QuestMsg, item: ItemMsg, skill_choice: SkillChoice }

const props = defineProps({
  p: { type: Object, required: true },
  // what this paragraph changes, such as { quests: [...] }
  changes: { type: Object, default: () => ({}) }
})
</script>
