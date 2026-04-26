<script setup lang="ts">
import { ref, computed, watch } from "vue";

// Types
interface AnalysisResponse {
  probability: number;
  level: "CRITIQUE" | "MODÉRÉ" | "CALME";
  details: { caps: boolean };
}

// État
const message = ref<string>("");
const isNight = ref<boolean>(false);
const isSensitive = ref<boolean>(false);
const score = ref<number>(0);
const level = ref<string>("CALME");
const isLoading = ref<boolean>(false);

// Calcul de la couleur d'ambiance
const themeColor = computed(() => {
  if (score.value > 70) return "bg-red-600";
  if (score.value > 30) return "bg-orange-500";
  return "bg-emerald-500";
});

// Appel API
const analyzeStatus = async () => {
  if (message.value.length < 3) {
    score.value = 0;
    return;
  }

  isLoading.value = true;
  try {
    const res = await fetch("http://localhost:8000/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text: message.value,
        is_night: isNight.value,
        is_sensitive: isSensitive.value,
      }),
    });
    const data: AnalysisResponse = await res.json();
    score.value = data.probability;
    level.value = data.level;
  } catch (err) {
    console.error("Erreur Backend:", err);
  } finally {
    isLoading.value = false;
  }
};

// Auto-analyse lors de la frappe (debounce simplifié)
let timer: number;
watch([message, isNight, isSensitive], () => {
  clearTimeout(timer);
  timer = setTimeout(analyzeStatus, 400);
});
</script>

<template>
  <div
    :class="[
      'min-h-screen flex items-center justify-center p-4 transition-colors duration-700',
      themeColor,
    ]"
  >
    <div class="w-full max-w-lg bg-white rounded-2xl shadow-2xl p-8">
      <header class="text-center mb-8">
        <h1 class="text-3xl font-black text-gray-800">TOXIC-O-METER</h1>
        <p class="text-gray-500 font-medium">Analyse probabiliste de conflit</p>
      </header>

      <div
        class="relative h-4 w-full bg-gray-200 rounded-full mb-8 overflow-hidden"
      >
        <div
          class="h-full transition-all duration-1000 ease-out"
          :class="score > 60 ? 'bg-red-500' : 'bg-blue-500'"
          :style="{ width: `${score}%` }"
        ></div>
      </div>

      <div class="flex justify-between items-center mb-6">
        <span class="text-sm font-bold text-gray-700 uppercase"
          >Probabilité de clash:</span
        >
        <span
          :class="[
            'text-2xl font-black',
            score > 60 ? 'text-red-600' : 'text-emerald-600',
          ]"
        >
          {{ score }}%
        </span>
      </div>

      <div class="space-y-6">
        <textarea
          v-model="message"
          placeholder="Écrivez le message ici..."
          class="w-full p-4 border-2 border-gray-100 rounded-xl focus:ring-4 focus:ring-opacity-20 transition-all outline-none h-32 text-gray-700 font-medium"
          :class="
            score > 60
              ? 'focus:ring-red-500 border-red-100'
              : 'focus:ring-blue-500'
          "
        ></textarea>

        <div class="grid grid-cols-2 gap-4">
          <button
            @click="isNight = !isNight"
            :class="[
              'p-3 rounded-xl border-2 transition-all font-bold',
              isNight
                ? 'bg-indigo-900 text-white border-indigo-900'
                : 'bg-gray-50 text-gray-400 border-gray-100',
            ]"
          >
            🌙 Mode Nuit
          </button>
          <button
            @click="isSensitive = !isSensitive"
            :class="[
              'p-3 rounded-xl border-2 transition-all font-bold',
              isSensitive
                ? 'bg-orange-500 text-white border-orange-500'
                : 'bg-gray-50 text-gray-400 border-gray-100',
            ]"
          >
            ⚠️ Sujet Sensible
          </button>
        </div>
      </div>

      <footer
        class="mt-8 pt-6 border-t border-gray-100 flex items-center justify-between"
      >
        <div class="flex items-center space-x-2">
          <div
            :class="['w-3 h-3 rounded-full animate-pulse', themeColor]"
          ></div>
          <span
            class="font-bold text-gray-600 uppercase tracking-widest text-xs"
            >Statut : {{ level }}</span
          >
        </div>
        <div v-if="isLoading" class="text-xs text-gray-400 font-bold italic">
          Calcul bayésien...
        </div>
      </footer>
    </div>
  </div>
</template>

<style>
/* Ajoute ici des styles personnalisés si besoin */
body {
  font-family: "Inter", sans-serif;
}
</style>
