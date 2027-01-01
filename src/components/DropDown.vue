<template>
  <Listbox v-model="selected" as="div" class="relative mx-auto my-4" :style="{ width: props.width }">
    <ListboxButton class="w-full flex justify-between border border-slate-400 bg-black px-3 py-2 text-left text-white">
      <span :class="{ 'text-slate-400': selectedLabel === undefined }">{{ selectedLabel ?? props.placeholder }}</span>
      <span aria-hidden="true">▾</span>
    </ListboxButton>
    <ListboxOptions
      class="absolute z-10 mt-1 w-full overflow-auto border border-slate-400 bg-black text-white focus:outline-none"
      :style="{ maxHeight: props.height }"
    >
      <ListboxOption v-for="option in props.options" :key="option.value" v-slot="{ active }" :value="option.value" as="template">
        <li class="cursor-pointer px-3 py-2" :class="{ 'bg-gr-outer-blue': active }">{{ option.label }}</li>
      </ListboxOption>
    </ListboxOptions>
  </Listbox>
</template>

<script setup>
import { computed } from 'vue'
import { Listbox, ListboxButton, ListboxOption, ListboxOptions } from '@headlessui/vue'

const props = defineProps({
  modelValue: {
    type: [String, Number],
    default: null
  },
  // { value, label }
  options: {
    type: Array,
    default: () => []
  },
  placeholder: {
    type: String,
    default: ''
  },
  height: {
    type: String,
    default: '200px'
  },
  width: {
    type: String,
    default: '250px'
  }
})
const emit = defineEmits(['update:modelValue'])

const selected = computed({
  get: () => props.modelValue,
  set: (value) => emit('update:modelValue', value)
})
const selectedLabel = computed(() => props.options.find(({ value }) => value === props.modelValue)?.label)
</script>
