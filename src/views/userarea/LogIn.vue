<template>
  <AccountForm title="Log in" :action="accountStore.login">
    Or <RouterLink class="underline" :to="{ name: 'signup', query: $route.query }">click here</RouterLink> to sign up!
  </AccountForm>
</template>

<script setup>
import AccountForm from '@/components/AccountForm.vue'
import { useAccountStore } from '@/store/account'

const accountStore = useAccountStore()
</script>
