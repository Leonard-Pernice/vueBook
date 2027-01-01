<template>
  <LoadingScreen v-if="loading" />
  <p v-else-if="error" class="text-white text-center mt-32">{{ error }}</p>
  <div v-else class="mt-20 mx-4 flex flex-col items-center justify-center">
    <img ref="image" class="max-w-[90%] h-auto my-4" :src="chapterStore.chapter.image || defaultImage" alt="" />
    <h1 class="text-white text-2xl">Chapter {{ chapterStore.chapter.number }}</h1>
    <h2 v-if="chapterStore.chapter.title" class="text-white text-xl">{{ chapterStore.chapter.title }}</h2>
    <div ref="text" class="w-full">
      <div v-for="p in chapterStore.chapter.paragraphs" :key="p.position" :data-position="p.position">
        <StoryParagraph :p="p" :changes="chapterStore.chapter.events[p.position]" />
      </div>
    </div>
    <div class="flex justify-between w-full text-white my-8">
      <span><RouterLink v-if="previous" :to="chapterRoute(chapterStore.book.id, previous.number)">← Chapter {{ previous.number }}</RouterLink></span>
      <span><RouterLink v-if="next" :to="chapterRoute(chapterStore.book.id, next.number)">Chapter {{ next.number }} →</RouterLink></span>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useEventListener } from '@vueuse/core'
import { errorMessages } from '@/api'
import defaultImage from '@/assets/img/chapterheads/chapter1.jpg'
import LoadingScreen from '@/components/LoadingScreen.vue'
import StoryParagraph from '@/components/StoryParagraph.vue'
import { chapterRoute, useChapterStore } from '@/store/chapter'
import { useNavigationStore } from '@/store'

const route = useRoute()
const chapterStore = useChapterStore()
const navigationStore = useNavigationStore()

const loading = ref(true)
const error = ref('')
const image = ref()
const text = ref()

const neighbour = (offset) => {
  const chapters = chapterStore.book?.chapters ?? []
  return chapters[chapters.findIndex(({ number }) => number === chapterStore.chapter?.number) + offset]
}
const previous = computed(() => neighbour(-1))
const next = computed(() => neighbour(1))

watch(() => [route.params.book, route.params.number], open, { immediate: true })

async function open([book, number]) {
  if (route.name !== 'chapter') return
  loading.value = true
  error.value = ''
  try {
    const isOpen = chapterStore.chapter?.number === Number(number) && chapterStore.book?.id === Number(book)
    if (!isOpen) await chapterStore.load(Number(book), Number(number))
    document.title = `Chapter ${number} | ${chapterStore.book.title}`
  } catch (problem) {
    error.value = problem.response?.status === 404 ? 'This chapter does not exist.' : errorMessages(problem).join(' ')
  }
  loading.value = false
  await nextTick()
  if (!error.value) await restorePosition()
}

// The reader has reached every paragraph that starts above the middle of the screen.
const readingLine = () => window.innerHeight / 2
let lastScroll = 0
let restoring = false

async function restorePosition() {
  restoring = true
  const paragraph = text.value.children[chapterStore.position - 1]
  await image.value.decode().catch(() => {}) // the text moves down once the image is there
  const top = paragraph && chapterStore.position > 1 ? paragraph.getBoundingClientRect().top + window.scrollY : 0
  window.scrollTo(0, Math.max(0, top - readingLine() + 1))
  lastScroll = window.scrollY
  requestAnimationFrame(() => {
    restoring = false
    trackPosition()
  })
}

function trackPosition() {
  if (loading.value || restoring || !text.value) return
  const paragraphs = text.value.children
  const atEnd = window.scrollY > 0 && window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2
  let low = 0
  let high = paragraphs.length
  while (low < high && !atEnd) {
    const middle = (low + high) >> 1
    if (paragraphs[middle].getBoundingClientRect().top <= readingLine()) low = middle + 1
    else high = middle
  }
  const reached = paragraphs[(atEnd ? high : low) - 1]
  chapterStore.reach(reached ? Number(reached.dataset.position) : 0)
}

useEventListener(window, 'resize', trackPosition)
useEventListener(document, 'scroll', () => {
  if (loading.value || restoring) return
  trackPosition()
  if (Math.abs(window.scrollY - lastScroll) >= 60) {
    navigationStore.showTopNav = window.scrollY < lastScroll
    lastScroll = window.scrollY
  }
})
</script>
