<template>
  <MenuPanel>
    <div class="h-10 my-4 text-[2rem] md:h-12 md:text-[2.5rem]"><GlowText content="Skills" /></div>
    <div class="grid grid-cols-3 gap-2 m-1 p-1">
      <div v-for="(skills, category) in categories" :key="category" class="text-center mx-4">
        <div class="border-b text-[1.5rem] p-1"><GlowText :content="category" /></div>
        <SkillTooltip v-for="skill in skills" :key="skill.id" :skill="skill">
          <div class="text-sm py-2" tabindex="0">{{ skill.name }}</div>
        </SkillTooltip>
      </div>
    </div>
    <div class="border-y text-sm text-center">Unspent Skillpoints: {{ accumulatedStatPoints(chapterStore.current.player?.level ?? 0) }}</div>
  </MenuPanel>
</template>

<script setup>
import { computed } from 'vue'
import GlowText from '@/components/GlowText.vue'
import MenuPanel from '@/components/MenuPanel.vue'
import SkillTooltip from '@/components/SkillTooltip.vue'
import { accumulatedStatPoints } from '@/help/story'
import { useChapterStore } from '@/store/chapter'

const chapterStore = useChapterStore()

// A type may have several parts, such as "Active, Ranged".
const categories = computed(() => {
  const result = { Basic: [], Active: [], Passive: [] }
  for (const skill of chapterStore.current.skills) {
    const category = ['Passive', 'Active'].find((name) => skill.type.toLowerCase().includes(name.toLowerCase()))
    result[category ?? 'Basic'].push(skill)
  }
  return result
})
</script>
