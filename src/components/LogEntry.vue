<template>
  <div class="mx-4 mt-4">
    <button type="button" class="border flex justify-center w-full h-16 overflow-hidden" :aria-expanded="isOpen" @click="isOpen = !isOpen">
      <GlowText :content="props.title" />
    </button>
    <Transition name="slide-fade">
      <div v-if="isOpen" class="grid grid-cols-2 border text-sm text-center overflow-hidden">
        <div v-if="props.entry.description" class="col-span-2 p-2"><GlowText :content="props.entry.description" /></div>
        <slot />
        <div class="border-r border-t p-1"><GlowText :content="`Tier: ${props.entry.tier}`" /></div>
        <div class="border-l border-t p-1"><GlowText :content="`Difficulty: ${props.entry.difficulty}`" /></div>
        <div class="col-span-2 border-y p-1"><GlowText :content="`Experience: ${expPoints(props.entry.exp)}`" /></div>
        <div v-for="reward in rewards" :key="reward" class="col-span-2 p-1"><GlowText :content="reward" /></div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import GlowText from '@/components/GlowText.vue'
import { expPoints } from '@/help/story'

const props = defineProps({
  title: { type: String, required: true },
  // a quest or an achievement
  entry: { type: Object, required: true }
})

const isOpen = ref(false)
const rewards = computed(() => {
  const { reward_title, reward, optional_reward } = props.entry
  return [reward_title, reward, optional_reward].filter(Boolean)
})
</script>

<style scoped>
.slide-fade-enter-active,
.slide-fade-leave-active {
  transition: all 0.3s ease-out;
}

.slide-fade-enter-from,
.slide-fade-leave-to {
  opacity: 0;
  transform: translateY(-0.5rem);
}
</style>
