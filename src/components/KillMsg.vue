<template>
  <div class="text-white py-1 my-3 mx-6 text-sm text-center border-y">
    You have killed [<span class="text-red-500">{{ props.p.text }}</span>]! Reward:
    <span class="text-green-400">{{ percent(props.p.exp) }}</span> Exp
  </div>
</template>

<script setup>
import { percent } from '@/help/story'

defineOptions({ inheritAttrs: false })
const props = defineProps({ p: { type: Object, required: true } })
</script>
