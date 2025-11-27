<template>
  <div class="container mt-5">
    <NuxtLink to="/stations" class="btn btn-secondary mb-3">⬅ Torna alla lista</NuxtLink>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="!station && !error" class="text-center text-muted">Caricamento...</div>

    <div v-if="station">
      <h2 class="mb-3">{{ station.name }}</h2>
      <p><strong>Indirizzo:</strong> {{ station.address }}</p>
      <p><strong>Sito:</strong> {{ station.site || 'N/D' }}</p>

      <h4 class="mt-4">📈 Medie ponderate (ultimi 7 giorni)</h4>
      <ul class="list-group mt-2">
        <li
          v-for="(value, key) in weighted"
          
          :key="key"
          class="list-group-item d-flex justify-content-between"
        >
          <span>{{ key }}</span>
          <span><strong>{{ value ?? 'N/D' }}</strong></span>
        </li>
      </ul>

      <div v-if="metrics.length" class="mt-4">
        <h4>Grafico ultimi 10 giorni</h4>
        <div class="mb-2">
          <label for="metricSelect">Seleziona metrica:</label>
          <select id="metricSelect" v-model="selectedMetric" class="form-select w-auto d-inline-block">
            <option v-for="m in metrics" :key="m.name" :value="m.name">{{ m.name }}</option>
          </select>
        </div>

        <svg :width="width" :height="height" class="border">
          <polyline
            v-if="selectedMetric"
            :points="linePoints(selectedMetric, 'min')"
            fill="none"
            stroke="red"
            stroke-width="2"
          />
          <polyline
            v-if="selectedMetric"
            :points="linePoints(selectedMetric, 'average')"
            fill="none"
            stroke="blue"
            stroke-width="2"
          />
          <polyline
            v-if="selectedMetric"
            :points="linePoints(selectedMetric, 'max')"
            fill="none"
            stroke="green"
            stroke-width="2"
          />
        </svg>

        <div class="mt-1">
          <span class="badge bg-danger me-1">Min</span>
          <span class="badge bg-primary me-1">Average</span>
          <span class="badge bg-success">Max</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRoute, useRuntimeConfig } from "#imports";

// ===== STATE VARIABLES  / variabili reattive=====
// Holds the current station's details
const station = ref(null);
// Holds the metrics array of the station
const metrics = ref([]);
// Holds the weighted averages for last 7 days
const weighted = ref({});
// Holds error messages
const error = ref(null);
// Stores the currently selected metric for the graph
const selectedMetric = ref(null);

// SVG dimensions for the line chart
const width = 500;
const height = 200;
const padding = 30;

// ===== LIFECYCLE HOOK =====
// Fetch station details and metrics when the component mounts
onMounted(async () => {
  try {
    const config = useRuntimeConfig();

    // chiamo il backend per prendere i dettagli della stazione
    const res1 = await $fetch(`${config.public.apiBase}/stations`);
    
    // dichiaro una variabile per tenere l'id della stazione corrispondente al site
    let siteId = null;

    // ciclo le stazioni per trovare quella con il site corrispondente al parametro nell'url
    res1.stations.forEach (station => {
      if (station.site === useRoute().params.id){
        // assegno l'id della stazione trovata 
      siteId = station.id;
      }
    });

    const res = await $fetch(`${config.public.apiBase}/stations/${siteId}`);

    if (res.error) throw new Error(res.message || "API error");

    // Save station and metrics
    station.value = res.station;
    weighted.value = res._weighted_averages_last7 || {};
    metrics.value = res.metrics || [];

    // Default: select the first metric if available
    if (metrics.value.length) selectedMetric.value = metrics.value[0].name;

  } catch (err) {
    error.value = err.message || "Error loading station data.";
  }
});

// ===== FUNCTIONS =====
// Returns the array of data points for a given metric
function getMetricPoints(metricName) {
  if (!metrics.value.length) return [];
  const metric = metrics.value.find((m) => m.name === metricName);
  return metric?.data_points || [];
}

// Calculates SVG polyline coordinates for the selected metric and type (min/average/max)
function linePoints(metricName, type) {
  const points = getMetricPoints(metricName);
  if (!points.length) return "";

  const values = points.map((p) => p[type] ?? 0);
  const maxValue = Math.max(...values, 1); // avoid division by 0
  const xStep = (width - 2 * padding) / (points.length - 1 || 1);

  return values
    .map((v, i) => {
      const x = padding + i * xStep;
      const y = height - padding - (v / maxValue) * (height - 2 * padding);
      return `${x},${y}`;
    })
    .join(" ");
}
</script>
