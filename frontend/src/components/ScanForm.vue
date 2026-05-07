<template>
  <div class="bg-gray-900 border border-gray-800 rounded-xl p-6 max-w-2xl">
    <div class="grid grid-cols-2 gap-4 mb-4">
      <div class="col-span-2">
        <label class="text-xs text-gray-400 mb-1 block">Target</label>
        <input v-model="form.target" placeholder="scanme.nmap.org o 192.168.1.0/24"
          class="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-sm font-mono focus:outline-none focus:border-green-500" />
      </div>
      <div>
        <label class="text-xs text-gray-400 mb-1 block">Porte</label>
        <input v-model="form.ports" placeholder="top100 / 80,443 / 1-1024"
          class="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-sm font-mono focus:outline-none focus:border-green-500" />
      </div>
      <div>
        <label class="text-xs text-gray-400 mb-1 block">Timeout (s)</label>
        <input v-model="form.timeout" type="number" step="0.1" min="0.1" max="10"
          class="w-full bg-gray-800 border border-gray-700 rounded-lg px-4 py-2 text-sm font-mono focus:outline-none focus:border-green-500" />
      </div>
      <div class="flex items-center gap-2">
        <input v-model="form.banners" type="checkbox" id="banners" class="accent-green-500" />
        <label for="banners" class="text-sm text-gray-400">Banner grabbing</label>
      </div>
    </div>

    <button @click="startScan" :disabled="loading"
      class="w-full bg-green-600 hover:bg-green-500 disabled:opacity-50 disabled:cursor-not-allowed text-white font-mono font-bold py-2 rounded-lg transition-colors">
      {{ loading ? 'Scansione in corso...' : 'Avvia scansione' }}
    </button>

    <p v-if="error" class="text-red-400 text-sm mt-3">{{ error }}</p>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'

const emit = defineEmits(['scan-complete'])

const form = reactive({
  target: '',
  ports: 'top100',
  timeout: 1.0,
  banners: true,
})

const loading = ref(false)
const error = ref(null)

async function startScan() {
  if (!form.target) { error.value = 'Inserisci un target'; return }
  loading.value = true
  error.value = null

  try {
    // Avvia la scansione
    const res = await fetch('/api/scan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(form),
    })
    const { scan_id, error: err } = await res.json()
    if (err) throw new Error(err)

    // Polling finché non è done
    const result = await pollScan(scan_id)
    emit('scan-complete', result)
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}

async function pollScan(scan_id) {
  while (true) {
    await new Promise(r => setTimeout(r, 800))
    const res = await fetch(`/api/scan/${scan_id}`)
    const data = await res.json()
    if (data.status === 'done') return data.result
    if (data.status === 'error') throw new Error(data.error)
  }
}
</script>