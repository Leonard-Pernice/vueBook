<template>
  <!-- Ideas for later: cover art, synopsis, genres, tags, content warnings, worlds, a review before submission -->
  <div class="pt-20">
    <div class="text-white border-white m-2 border-y-2 justify-center flex">
      <RouterLink to="/account">Back to Account</RouterLink>
    </div>
    <p v-if="books && !books.length" class="text-white text-center my-8">
      You need a book first. <RouterLink class="underline" to="/account">Create one on your account page.</RouterLink>
    </p>
    <form v-else-if="books" class="mx-2 pb-8 text-white" @submit.prevent="save">
      <DropDown v-model="bookId" :options="bookOptions" placeholder="Select a book..." />
      <div class="flex gap-2 my-4">
        <label>Chapter <input v-model.number="number" type="number" min="1" step="1" required class="w-20 px-2 py-1 text-gray-700" /></label>
        <input v-model="title" maxlength="255" placeholder="Title (optional)" aria-label="Title" class="grow px-3 text-gray-700" />
      </div>
      <RichTextEditor v-model="text" />
      <p class="text-sm my-2">Chapters are shown as plain text for now, so bold, links and other formatting are not saved.</p>
      <div v-if="errors.length" role="alert" class="bg-red-700 p-4 my-4">
        <p v-for="error in errors" :key="error">{{ error }}</p>
      </div>
      <button :disabled="isBusy" class="w-full bg-green-600 hover:bg-green-700 disabled:opacity-40 py-2 px-4 rounded-md">Save chapter</button>
    </form>
    <div v-else-if="errors.length" role="alert" class="bg-red-700 text-white p-4 m-2">{{ errors.join(' ') }}</div>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { onBeforeRouteLeave, useRouter } from 'vue-router'
import api, { errorMessages } from '@/api'
import DropDown from '@/components/DropDown.vue'
import RichTextEditor from '@/components/RichTextEditor.vue'
import { chapterRoute, useChapterStore } from '@/store/chapter'

const router = useRouter()
const chapterStore = useChapterStore()

const books = ref(null)
const bookId = ref(null)
const number = ref(1)
const title = ref('')
const text = ref('')
const errors = ref([])
const isBusy = ref(false)
let isSaved = false

const bookOptions = computed(() => books.value.map(({ id, title }) => ({ value: id, label: title })))

// Suggest the number after the book's last chapter.
watch(bookId, (id) => {
  const { chapters } = books.value.find((book) => book.id === id)
  number.value = Math.max(0, ...chapters.map((chapter) => chapter.number)) + 1
})

onMounted(async () => {
  window.addEventListener('beforeunload', warnBeforeClosing)
  try {
    books.value = (await api.get('books/')).data.filter((book) => book.is_owner)
    if (books.value.length === 1) bookId.value = books.value[0].id
  } catch (error) {
    errors.value = errorMessages(error)
  }
})
onBeforeUnmount(() => window.removeEventListener('beforeunload', warnBeforeClosing))

/** One entry per paragraph, heading or list item, in the format of the chapter files. */
function readEntries() {
  const content = new DOMParser().parseFromString(text.value, 'text/html')
  content.querySelectorAll('br').forEach((lineBreak) => lineBreak.replaceWith(' '))
  return [...content.querySelectorAll('p, h1, h2, h3, h4, h5, h6, pre')]
    .map((block) => block.textContent.trim())
    .filter(Boolean)
    .map((paragraph) => [{}, paragraph])
}

async function save() {
  const content = readEntries()
  errors.value = []
  if (!bookId.value) errors.value.push('Select a book.')
  if (!content.length) errors.value.push('Write some text first.')
  if (errors.value.length) return

  isBusy.value = true
  try {
    // "If-None-Match: *" makes the server refuse to replace a chapter that already exists.
    await api.put(`books/${bookId.value}/chapters/${number.value}/`, { title: title.value, content }, { headers: { 'If-None-Match': '*' } })
    isSaved = true
    chapterStore.unload()
    await router.push(chapterRoute(bookId.value, number.value))
  } catch (error) {
    errors.value = errorMessages(error)
  } finally {
    isBusy.value = false
  }
}

const hasUnsavedText = () => !isSaved && readEntries().length > 0

function warnBeforeClosing(event) {
  if (hasUnsavedText()) event.preventDefault()
}

onBeforeRouteLeave(() => !hasUnsavedText() || window.confirm('Leave without saving this chapter?'))
</script>
