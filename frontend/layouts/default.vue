<template>
  <div>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
      <div class="container">
        <NuxtLink to="/" class="navbar-brand">Air Quality Dashboard</NuxtLink>
        <div class="collapse navbar-collapse">
          <ul class="navbar-nav ms-auto">
            <li class="nav-item">
              <NuxtLink to="/stations" class="nav-link">Stazioni</NuxtLink>
            </li>
          </ul>
        </div>
      </div>
    </nav>
    <div class="container">
      <slot />
    </div>
  </div>
</template>

<script setup>
// Import Bootstrap CSS globally
import "bootstrap/dist/css/bootstrap.min.css";
</script>