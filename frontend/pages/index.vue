<template>
  <div class="container text-center mt-5">
    <h1 class="mb-4">Air Quality Dashboard</h1>
    <p class="lead mb-4">
      Visualizza le stazioni disponibili e i loro dati aggiornati.
    </p>

    <!-- NuxtLink è il tag speciale di Nuxt per la navigazione interna (non ricarica la pagina). -->
     
    <NuxtLink to="/stations" class="btn btn-primary btn-lg">
      Vai alle Stazioni
    </NuxtLink>
  </div>
</template>

<script setup>
// Non serve logica per ora
</script>

<style scoped>
h1 {
  font-weight: 700;
}
</style>
