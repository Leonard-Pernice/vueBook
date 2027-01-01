<template>
  <MenuPanel>
    <p v-if="!quests.length" class="text-center">No quests yet.</p>
    <LogEntry v-for="quest in quests" :key="quest.id" :title="quest.status === 'Completed' ? `✓ ${quest.name}` : quest.name" :entry="quest">
      <div v-if="quest.optional_description" class="col-span-2 p-2"><GlowText :content="quest.optional_description" /></div>
    </LogEntry>
  </MenuPanel>
</template>

<script setup>
import { computed } from 'vue'
import GlowText from '@/components/GlowText.vue'
import LogEntry from '@/components/LogEntry.vue'
import MenuPanel from '@/components/MenuPanel.vue'
import { useChapterStore } from '@/store/chapter'

const chapterStore = useChapterStore()
const quests = computed(() => chapterStore.current.quests)
</script>
