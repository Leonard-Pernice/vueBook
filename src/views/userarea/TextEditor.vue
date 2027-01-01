<template>
    <!-- Wrap in Suspense for loading Data! -->
    <div class="text-white border-white m-2 border-y-2 justify-center flex">
        <RouterLink to="/account">Back to Account</RouterLink>
    </div>
    <div class="text-white">
        <div>
            Something
            <DropDown
                v-model="selectedStory"
                :options="stories"
                placeholder="Select a story..."
            ></DropDown>
        </div>
        <div>
            --- Button (conditional -> No Story exists yet): Create new Story ---
        </div>
        <div>
            --- Title (conditional -> Story) ---
        </div>
        <div>
            --- Cover Art (conditional -> Story) ---
        </div>
        <div id="optional_stuff" v-if="false">

            <div>
                --- Synopsis --- (conditional -> first chapter)
            </div>
            <div>
                --- Genres --- (conditional -> first chapter)
            </div>
            <div>
                --- Tags --- (conditional -> first chapter)
            </div>
            <div>
                --- Content Warnings --- (conditional -> first chapter)
            </div>
            
        </div>
        <div>
            --- Dropdown (conditional -> Story): Select Chapter ---
        </div>
        <div>
            --- Button (conditional -> Story): Create new Chapter ---
        </div>
        <div>
            --- Dropdown (conditional -> Story): Select World ---
        </div>
        <div>
            --- Small Button with popup: Create new World ---
        </div>
    </div>
    <div class="mx-2">
        <RichTextEditor v-model="value"></RichTextEditor>
    </div>
    <div class="text-white">
        <div>
            --- Explanations? (Review process before submission?) ---
        </div>
        <div>
            --- Button: Submit Chapter ---
        </div>
    </div>
    </template>

<script setup>
import { onMounted, ref } from 'vue'
import api from '@/api'
import DropDown from '@/components/DropDown.vue'
import RichTextEditor from '@/components/RichTextEditor.vue'

const stories = ref([])
const selectedStory = ref(null)
const value = ref('<p>Some Text.</p>')

onMounted(async () => {
  const { data: books } = await api.get('books/')
  stories.value = books.filter((book) => book.is_owner).map((book) => book.title)
})
</script>
