<template>
  <div class="fixed h-screen w-4 z-10 top-0 right-0 overflow-x-visible overflow-y-hidden bg-black">
    <div class="flex align-middle justify-center flex-col h-full">
      <div v-for="stat in bars" :key="stat.id" class="flex self-center mx-0 h-auto">
        <div class="progress flex my-1 float-left w-2 h-32 max-h-fit bg-black border-solid border-white border">
          <div
            class="w-full h-0 transition ease-in-out delay-500"
            role="progressbar"
            :aria-label="stat.name"
            :aria-valuenow="stat.bar"
            aria-valuemin="0"
            :aria-valuemax="statTotal(stat)"
            :style="{ height: (stat.bar / statTotal(stat)) * 100 + '%', background: COLORS[stat.name] }"
          ></div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { statTotal } from '@/help/story'
import { useChapterStore } from '@/store/chapter'

const COLORS = { Vitality: 'red', Momentum: 'green', Charisma: 'pink', Spirit: 'blue' }

const chapterStore = useChapterStore()
const bars = computed(() => (chapterStore.current?.stats ?? []).filter((stat) => stat.name in COLORS && statTotal(stat) > 0))
</script>
