<template>
  <div class="flex items-center justify-center my-8">
    <div class="w-96 bg-gradient-radial from-gr-inner-blue to-gr-outer-blue text-white text-center">
      <div class="border-8 border-solid border-image-source border-image-slice m-2">
        <div class="text-xl border-b border-white mx-4">
          You have reached <span class="text-green-400">Level {{ props.changes.players[0].level }}</span>!
        </div>
        <div class="my-2">
          You gain:
          <div v-for="reward in props.p.text.split('\n')" :key="reward" class="py-3">
            <GlowText :content="reward" />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import GlowText from '@/components/GlowText.vue'

const props = defineProps({
  p: { type: Object, required: true },
  changes: { type: Object, required: true }
})
</script>
