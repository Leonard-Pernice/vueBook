<template>
  <AccountForm title="Sign up" :action="accountStore.signUp" confirm>
    Or <RouterLink class="underline" :to="{ name: 'login', query: $route.query }">click here</RouterLink> to log in!
  </AccountForm>
</template>

<script setup>
import AccountForm from '@/components/AccountForm.vue'
import { useAccountStore } from '@/store/account'

const accountStore = useAccountStore()
</script>
