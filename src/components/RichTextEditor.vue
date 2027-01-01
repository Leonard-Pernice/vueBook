<template>
  <div v-if="editor" class="border border-slate-400 text-white">
    <div class="flex flex-wrap gap-1 border-b border-slate-400 p-2" role="toolbar" aria-label="Text formatting">
      <button
        v-for="button in buttons"
        :key="button.label"
        type="button"
        class="border border-slate-600 px-2 py-1 text-sm disabled:opacity-40"
        :class="{ 'bg-gr-outer-blue': button.active?.() }"
        :aria-pressed="button.active?.()"
        :disabled="button.disabled?.()"
        @click="button.run"
      >
        {{ button.label }}
      </button>
    </div>
    <EditorContent :editor="editor" />
  </div>
</template>

<script setup>
import { watch } from 'vue'
import { EditorContent, useEditor } from '@tiptap/vue-3'
import StarterKit from '@tiptap/starter-kit'

// v-model holds the content as an HTML string
const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  }
})
const emit = defineEmits(['update:modelValue'])

const editor = useEditor({
  content: props.modelValue,
  extensions: [StarterKit.configure({ link: { openOnClick: false } })],
  onUpdate: ({ editor }) => emit('update:modelValue', editor.getHTML())
})

watch(
  () => props.modelValue,
  (value) => {
    if (editor.value && value !== editor.value.getHTML()) {
      editor.value.commands.setContent(value, { emitUpdate: false })
    }
  }
)

const chain = () => editor.value.chain().focus()
const isActive = (...args) => editor.value.isActive(...args)

function setLink () {
  const url = window.prompt('Link URL (leave empty to remove)', editor.value.getAttributes('link').href || 'https://')
  if (url === null) return
  const link = chain().extendMarkRange('link')
  if (url.trim() === '') link.unsetLink().run()
  else link.setLink({ href: url.trim() }).run()
}

const buttons = [
  { label: 'Bold', run: () => chain().toggleBold().run(), active: () => isActive('bold') },
  { label: 'Italic', run: () => chain().toggleItalic().run(), active: () => isActive('italic') },
  { label: 'Underline', run: () => chain().toggleUnderline().run(), active: () => isActive('underline') },
  { label: 'Strike', run: () => chain().toggleStrike().run(), active: () => isActive('strike') },
  { label: 'Heading', run: () => chain().toggleHeading({ level: 2 }).run(), active: () => isActive('heading', { level: 2 }) },
  { label: 'Bullets', run: () => chain().toggleBulletList().run(), active: () => isActive('bulletList') },
  { label: 'Numbers', run: () => chain().toggleOrderedList().run(), active: () => isActive('orderedList') },
  { label: 'Quote', run: () => chain().toggleBlockquote().run(), active: () => isActive('blockquote') },
  { label: 'Link', run: setLink, active: () => isActive('link') },
  { label: 'Undo', run: () => chain().undo().run(), disabled: () => !editor.value.can().undo() },
  { label: 'Redo', run: () => chain().redo().run(), disabled: () => !editor.value.can().redo() }
]
</script>

<style>
/* Tailwind's reset strips these, so restore them inside the editor */
.tiptap { min-height: 300px; padding: 0.75rem; outline: none; }
.tiptap p { margin-bottom: 0.75rem; }
.tiptap h2 { font-size: 1.5rem; margin-bottom: 0.75rem; }
.tiptap ul { list-style: disc; padding-left: 1.5rem; }
.tiptap ol { list-style: decimal; padding-left: 1.5rem; }
.tiptap blockquote { border-left: 3px solid #94a3b8; padding-left: 1rem; }
.tiptap a { text-decoration: underline; color: #93c5fd; }
</style>
