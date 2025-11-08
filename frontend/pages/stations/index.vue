<template>
  <div class="container mt-5">
    <h2 class="mb-4">Elenco Stazioni</h2>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <ul class="list-group">
      <li 
        v-for="s in stations" 
        :key="s.id" 
        class="list-group-item list-group-item-action"
        @click="goToDetail(s.id)"
        style="cursor:pointer"
      >
        <strong>{{ s.name }}</strong> — {{ s.address }}
      </li>
    </ul>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRouter, useRuntimeConfig } from "#imports";

// ===== STATE =====
// Holds the list of stations fetched from the API
const stations = ref([]);
// Holds any error message that occurs during fetch
const error = ref(null);

const router = useRouter();
const config = useRuntimeConfig();

// Log the API base URL for debugging
console.log("API base URL:", config.public.apiBase);

// ===== LIFECYCLE HOOK =====
// Fetch the list of stations when the component is mounted
onMounted(async () => {
  try {
    // Call the Flask backend using the public API base URL
    const res = await $fetch(`${config.public.apiBase}/stations`);

    // Save the fetched stations array or empty if undefined
    stations.value = res.stations || [];
  } catch (err) {
    // Handle any errors during fetching
    error.value = err.message || "Errore nel caricamento delle stazioni";
  }
});

// ===== METHODS =====
// Navigate to the station detail page when a station is clicked
function goToDetail(id) {
  router.push(`/stations/${id}`);
}
</script>
