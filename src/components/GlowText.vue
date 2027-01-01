<template>
  <div class="relative flex items-center justify-center w-full h-full text-center">
    <div class="absolute text-blue-400 blur" aria-hidden="true">{{ props.content }}</div>
    <div class="relative text-blue-300">{{ props.content }}</div>
    <div class="absolute mix-blend-overlay" aria-hidden="true">{{ props.content }}</div>
  </div>
</template>

<script setup>
const props = defineProps({
  content: {
    type: String,
    default: ''
  }
})
</script>
