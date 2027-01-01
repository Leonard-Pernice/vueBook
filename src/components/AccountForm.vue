<template>
  <div class="min-h-screen flex items-center justify-center font-sans text-white">
    <form class="w-80" @submit.prevent="submit">
      <h1 class="text-4xl text-center italic tracking-wide mb-4">{{ props.title }}</h1>
      <hr />
      <label class="block text-sm mt-4">
        Email Address
        <input v-model="email" type="email" autocomplete="username" required :class="INPUT" />
      </label>
      <label class="block text-sm mt-4">
        Password
        <input v-model="password" :type="passwordType" :autocomplete="props.confirm ? 'new-password' : 'current-password'" required :class="INPUT" />
      </label>
      <label v-if="props.confirm" class="block text-sm mt-4">
        Repeat Password
        <input v-model="repeated" :type="passwordType" autocomplete="new-password" required :class="INPUT" />
      </label>
      <label class="block text-sm my-4"><input v-model="isVisible" type="checkbox" /> Show password</label>
      <div v-if="errors.length" role="alert" class="bg-red-500 p-4 mb-4 rounded-md">
        <p v-for="error in errors" :key="error">{{ error }}</p>
      </div>
      <button :disabled="isBusy" class="bg-green-600 hover:bg-green-700 disabled:opacity-50 font-bold py-2 px-4 mb-4 rounded-md w-full">
        {{ props.title }}
      </button>
      <hr />
      <slot />
    </form>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { errorMessages } from '@/api'

const INPUT = 'block border rounded w-full py-2 px-3 mt-1 text-gray-700'

const props = defineProps({
  title: { type: String, required: true },
  // called with the email address and password
  action: { type: Function, required: true },
  confirm: Boolean
})

const route = useRoute()
const router = useRouter()

const email = ref('')
const password = ref('')
const repeated = ref('')
const isVisible = ref(false)
const isBusy = ref(false)
const errors = ref([])
const passwordType = computed(() => (isVisible.value ? 'text' : 'password'))

async function submit() {
  if (props.confirm && password.value !== repeated.value) {
    errors.value = ["The passwords don't match."]
    return
  }
  errors.value = []
  isBusy.value = true
  try {
    await props.action(email.value, password.value)
    const to = route.query.to
    router.push(typeof to === 'string' && to.startsWith('/') ? to : '/account')
  } catch (error) {
    errors.value = errorMessages(error)
  } finally {
    isBusy.value = false
  }
}
</script>
