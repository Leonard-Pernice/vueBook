<template>
  <div class="pt-20 pb-8 text-white max-w-xl mx-auto">
    <h1 class="text-5xl text-center">My Account</h1>
    <p class="text-center my-4">{{ accountStore.user?.email }}</p>

    <section v-for="book in books" :key="book.id" class="border p-4 my-6">
      <h2 class="text-2xl">{{ book.title }}</h2>
      <ul class="my-2">
        <li v-if="!book.chapters.length">No chapters yet.</li>
        <li v-for="chapter in book.chapters" :key="chapter.number">
          <RouterLink class="underline" :to="chapterRoute(book.id, chapter.number)">Chapter {{ chapter.number }}</RouterLink>
          {{ chapter.title }}
        </li>
      </ul>
      <label class="block">
        Import chapters (the file names must contain the chapter number)
        <input type="file" accept=".json" multiple :disabled="isBusy" class="block my-2" @change="importFiles(book, $event.target)" />
      </label>
    </section>

    <form class="border p-4 my-6 flex gap-2" @submit.prevent="createBook">
      <input v-model="newTitle" required maxlength="100" placeholder="Title of a new book" aria-label="Title of a new book" class="grow px-3 text-gray-700" />
      <button :class="BUTTON">Create</button>
    </form>

    <div v-if="messages.length" role="status" class="border border-green-400 p-4 my-6">
      <p v-for="message in messages" :key="message">{{ message }}</p>
    </div>
    <div v-if="errors.length" role="alert" class="bg-red-700 p-4 my-6">
      <p v-for="error in errors" :key="error">{{ error }}</p>
    </div>

    <RouterLink to="/account/create-chapter" class="block text-center my-6" :class="BUTTON">Create a new Chapter</RouterLink>
    <button class="w-full bg-red-600 hover:bg-red-700 py-2 px-4 rounded-md" @click="logout">Log out</button>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import api, { errorMessages } from '@/api'
import { useAccountStore } from '@/store/account'
import { chapterRoute, useChapterStore } from '@/store/chapter'

const BUTTON = 'bg-green-600 hover:bg-green-700 py-2 px-4 rounded-md'

const router = useRouter()
const accountStore = useAccountStore()
const chapterStore = useChapterStore()

const books = ref([])
const newTitle = ref('')
const isBusy = ref(false)
const messages = ref([])
const errors = ref([])

onMounted(() => attempt(loadBooks))

async function loadBooks() {
  books.value = (await api.get('books/')).data.filter((book) => book.is_owner)
}

async function attempt(action) {
  errors.value = []
  isBusy.value = true
  try {
    await action()
  } catch (error) {
    errors.value = error.response || error.isAxiosError ? errorMessages(error) : [error.message]
  } finally {
    isBusy.value = false
  }
}

function createBook() {
  return attempt(async () => {
    await api.post('books/', { title: newTitle.value })
    newTitle.value = ''
    await loadBooks()
  })
}

async function importFiles(book, input) {
  messages.value = []
  await attempt(async () => {
    const files = [...input.files].map((file) => ({ file, number: parseInt(file.name.match(/\d+/)?.[0]) }))
    const unnumbered = files.find(({ number }) => isNaN(number))
    if (unnumbered) throw new Error(`There is no chapter number in the file name "${unnumbered.file.name}".`)
    // Chapters build on each other, so the order matters.
    for (const { file, number } of files.sort((a, b) => a.number - b.number)) {
      const { data } = await api.put(`books/${book.id}/chapters/${number}/`, await readJson(file))
      messages.value.push(`Imported chapter ${number} with ${data.paragraphs} paragraphs.`)
      chapterStore.unload()
    }
  })
  input.value = ''
  const importErrors = errors.value
  await attempt(loadBooks)
  errors.value = [...importErrors, ...errors.value]
}

async function readJson(file) {
  try {
    return JSON.parse(await file.text())
  } catch {
    throw new Error(`"${file.name}" is not a valid JSON file.`)
  }
}

function logout() {
  return attempt(async () => {
    await accountStore.logout()
    router.push('/login')
  })
}
</script>
