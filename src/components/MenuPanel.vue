<template>
  <div class="relative mt-16 mx-4 md:mt-24 bg-gradient-radial from-gr-inner-blue to-gr-outer-blue text-white overflow-x-hidden">
    <OrnamentRow center="bg-big-swirl" />
    <slot />
    <OrnamentRow center="bg-lying-x" class="mt-2" />
  </div>
</template>

<script setup>
import OrnamentRow from '@/components/OrnamentRow.vue'
</script>
