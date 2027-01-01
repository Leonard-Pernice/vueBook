<template>
  <div class="fixed h-screen w-auto z-10 top-5 left-0 overflow-y-auto bg-black text-white my-5 px-2 leading-7">
    <p v-if="!chapterStore.book">No book is open.</p>
    <template v-else>
      <RouterLink
        v-for="chapter in chapterStore.book.chapters"
        :key="chapter.number"
        class="block"
        active-class="text-green-400"
        :to="chapterRoute(chapterStore.book.id, chapter.number)"
      >
        Chapter {{ chapter.number }}<template v-if="chapter.title">: {{ chapter.title }}</template>
      </RouterLink>
    </template>
  </div>
</template>

<script setup>
import { chapterRoute, useChapterStore } from '@/store/chapter'

const chapterStore = useChapterStore()
</script>
