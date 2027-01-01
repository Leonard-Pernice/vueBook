<template>
  <MenuPanel>
    <p v-if="!achievements.length" class="text-center">No achievements yet.</p>
    <LogEntry v-for="achievement in achievements" :key="achievement.id" :title="achievement.name" :entry="achievement" />
  </MenuPanel>
</template>

<script setup>
import { computed } from 'vue'
import LogEntry from '@/components/LogEntry.vue'
import MenuPanel from '@/components/MenuPanel.vue'
import { useChapterStore } from '@/store/chapter'

const chapterStore = useChapterStore()
const achievements = computed(() => chapterStore.current.achievements)
</script>
