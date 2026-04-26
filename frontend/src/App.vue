<script setup lang="ts">
import { ref, onMounted } from 'vue'

// État de la maison
const state = ref({
  window_open: false,
  alarm_on: true,
  is_night: false
})

const risk = ref(0)
const status = ref('SÉCURISÉ')
const message = ref('')

// Fonction pour envoyer les données au serveur
const updateAnalysis = async () => {
  try {
    const res = await fetch('http://localhost:8000/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(state.value)
    })
    const data = await res.json()
    risk.value = data.risk_percentage
    status.value = data.status
    message.value = data.message
  } catch (err) {
    console.error("Le backend n'est pas lancé !")
  }
}

// Lancer une analyse au démarrage
onMounted(updateAnalysis)
</script>

<template>
  <div class="min-h-screen bg-gray-100 flex items-center justify-center p-6 font-sans">
    <div class="bg-white w-full max-w-md rounded-[2.5rem] shadow-2xl p-8 border border-gray-200">
      
      <header class="text-center mb-8">
        <h1 class="text-3xl font-black text-gray-800 tracking-tight">HomeSafe AI</h1>
        <p class="text-gray-400 font-medium">Diagnostic de sécurité intelligent</p>
      </header>

      <div :class="['p-8 rounded-3xl mb-8 transition-all duration-500 text-center border-b-8', 
                    risk > 50 ? 'bg-red-50 border-red-200' : risk > 20 ? 'bg-orange-50 border-orange-200' : 'bg-emerald-50 border-emerald-200']">
        <div class="text-6xl mb-4">{{ risk > 50 ? '🚨' : risk > 20 ? '⚠️' : '🛡️' }}</div>
        <div class="text-4xl font-black mb-1" :class="risk > 50 ? 'text-red-600' : risk > 20 ? 'text-orange-600' : 'text-emerald-600'">
          {{ risk }}%
        </div>
        <div class="font-bold uppercase tracking-widest text-sm opacity-60">{{ status }}</div>
      </div>

      <div class="space-y-4">
        <div class="flex items-center justify-between p-4 bg-gray-50 rounded-2xl hover:bg-gray-100 transition-colors">
          <span class="font-bold text-gray-700">Fenêtre du salon</span>
          <button @click="state.window_open = !state.window_open; updateAnalysis()"
            :class="['px-6 py-2 rounded-xl font-black transition-all', state.window_open ? 'bg-orange-500 text-white shadow-lg shadow-orange-200' : 'bg-white text-gray-400 border border-gray-200']">
            {{ state.window_open ? 'OUVERTE' : 'FERMÉE' }}
          </button>
        </div>

        <div class="flex items-center justify-between p-4 bg-gray-50 rounded-2xl hover:bg-gray-100 transition-colors">
          <span class="font-bold text-gray-700">Système Alarme</span>
          <button @click="state.alarm_on = !state.alarm_on; updateAnalysis()"
            :class="['px-6 py-2 rounded-xl font-black transition-all', state.alarm_on ? 'bg-emerald-500 text-white shadow-lg shadow-emerald-200' : 'bg-white text-gray-400 border border-gray-200']">
            {{ state.alarm_on ? 'ARMÉ' : 'OFF' }}
          </button>
        </div>

        <div class="flex items-center justify-between p-4 bg-gray-50 rounded-2xl hover:bg-gray-100 transition-colors">
          <span class="font-bold text-gray-700">Période</span>
          <button @click="state.is_night = !state.is_night; updateAnalysis()"
            :class="['px-6 py-2 rounded-xl font-black transition-all', state.is_night ? 'bg-indigo-900 text-white shadow-lg shadow-indigo-200' : 'bg-yellow-400 text-white shadow-lg shadow-yellow-100']">
            {{ state.is_night ? 'NUIT' : 'JOUR' }}
          </button>
        </div>
      </div>

      <div class="mt-8 text-center text-sm font-medium text-gray-500 italic">
        "{{ message }}"
      </div>
    </div>
  </div>
</template>