<template>
  <div class="min-h-screen bg-gray-950 text-gray-100 p-8">
    <header class="mb-10">
      <h1 class="text-3xl font-bold text-green-400 font-mono">port-scanner</h1>
      <p class="text-gray-500 text-sm mt-1">TCP port scanner — by Mirko</p>
    </header>
    <ScanForm @scan-complete="results = $event" />
    <ScanResults v-if="results" :data="results" class="mt-10" />
  </div>
</template>

<script setup>
import { ref } from 'vue'
import ScanForm from './components/ScanForm.vue'
import ScanResults from './components/ScanResults.vue'

const results = ref(null)
</script>