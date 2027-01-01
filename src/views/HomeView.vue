<template>
  <div class="text-white text-center mt-32">
    <p v-if="message">{{ message }}</p>
    <LoadingScreen v-else />
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import api, { errorMessages } from '@/api'
import LoadingScreen from '@/components/LoadingScreen.vue'
import { chapterRoute, useChapterStore } from '@/store/chapter'

const router = useRouter()
const chapterStore = useChapterStore()
const message = ref('')

// Continue where the reader left off, or start the first book.
onMounted(async () => {
  if (await chapterStore.ensureLoaded()) return router.replace(chapterStore.route)
  try {
    const { data: books } = await api.get('books/')
    const book = books.find(({ chapters }) => chapters.length > 0)
    if (book) return router.replace(chapterRoute(book.id, book.chapters[0].number))
    message.value = 'There is nothing to read yet. Log in to import the first chapter.'
  } catch (error) {
    message.value = errorMessages(error).join(' ')
  }
})
</script>
