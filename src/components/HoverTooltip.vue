<template>
  <div>
    <div ref="reference" @mouseenter="show" @mouseleave="isOpen = false" @focusin="show" @focusout="isOpen = false">
      <slot />
    </div>
    <div
      v-show="isOpen"
      ref="floating"
      role="tooltip"
      class="absolute top-0 left-0 z-50 w-max max-w-sm bg-gradient-radial from-gr-inner-blue to-gr-outer-blue text-sm text-white px-3 py-1.5 rounded-md cursor-default border-2 border-cyan-500"
    >
      <slot name="tooltip" />
      <div ref="arrowElement" class="absolute bg-gr-inner-blue h-2 w-2 rotate-45 border-2 border-cyan-500"></div>
    </div>
  </div>
</template>

<script setup>
import { nextTick, ref } from 'vue'
import { arrow, computePosition, flip, offset, shift } from '@floating-ui/dom'

const props = defineProps({
  placement: { type: String, default: 'right' }
})

const OPPOSITE = { left: 'right', right: 'left', bottom: 'top', top: 'bottom' }
const px = (value) => (value == null ? '' : `${value}px`)

const reference = ref()
const floating = ref()
const arrowElement = ref()
const isOpen = ref(false)

async function show() {
  isOpen.value = true
  await nextTick()
  const { x, y, middlewareData, placement } = await computePosition(reference.value, floating.value, {
    placement: props.placement,
    middleware: [offset(8), flip(), shift({ padding: 5 }), arrow({ element: arrowElement.value })]
  })
  if (!floating.value) return
  Object.assign(floating.value.style, { left: px(x), top: px(y) })
  Object.assign(arrowElement.value.style, {
    left: px(middlewareData.arrow.x),
    top: px(middlewareData.arrow.y),
    right: '',
    bottom: '',
    [OPPOSITE[placement.split('-')[0]]]: '-5px'
  })
}
</script>
