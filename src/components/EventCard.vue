<template>
  <div class="flex items-center justify-center my-8">
    <div class="bg-gradient-radial from-gr-inner-blue to-gr-outer-blue text-white text-center" :class="props.width">
      <div class="border-white border m-2 overflow-hidden">
        <OrnamentRow :center="props.top" />
        <slot />
        <OrnamentRow :center="props.bottom" height="h-8" single />
      </div>
    </div>
  </div>
</template>

<script setup>
import OrnamentRow from '@/components/OrnamentRow.vue'

const props = defineProps({
  top: { type: String, required: true },
  bottom: { type: String, required: true },
  width: { type: String, default: 'w-96' }
})
</script>
