<template>
  <div class="max-w-4xl">
    <div class="flex items-center justify-between mb-4">
      <div>
        <h2 class="text-xl font-bold font-mono text-green-400">{{ data.target }}</h2>
        <p class="text-gray-500 text-sm font-mono">{{ data.ip }} — {{ data.total_ports }} porte scansionate</p>
      </div>
      <span class="text-sm px-3 py-1 rounded-full font-mono"
        :class="data.open_ports.length > 0 ? 'bg-green-900 text-green-300' : 'bg-gray-800 text-gray-400'">
        {{ data.open_ports.length }} aperte
      </span>
    </div>

    <div v-if="data.open_ports.length === 0" class="text-gray-500 text-sm font-mono">
      Nessuna porta aperta trovata.
    </div>

    <table v-else class="w-full text-sm font-mono border-collapse">
      <thead>
        <tr class="text-gray-400 border-b border-gray-800">
          <th class="text-left py-2 pr-6">Porta</th>
          <th class="text-left py-2 pr-6">Stato</th>
          <th class="text-left py-2 pr-6">Servizio</th>
          <th class="text-left py-2">Banner</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="port in data.open_ports" :key="port.port"
          class="border-b border-gray-800 hover:bg-gray-900 transition-colors">
          <td class="py-2 pr-6 text-green-400 font-bold">{{ port.port }}</td>
          <td class="py-2 pr-6">
            <span class="px-2 py-0.5 rounded text-xs bg-green-900 text-green-300">{{ port.state }}</span>
          </td>
          <td class="py-2 pr-6 text-gray-300">{{ port.service }}</td>
          <td class="py-2 text-gray-500 truncate max-w-xs">{{ port.banner || '—' }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
defineProps({ data: Object })
</script>