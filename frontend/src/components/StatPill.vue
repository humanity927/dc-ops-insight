<script setup lang="ts">
defineProps<{
  label: string
  value: string | number
  tone?: 'cyan' | 'green' | 'amber' | 'rose' | 'violet'
}>()
</script>

<template>
  <div class="stat-pill" :class="`stat-pill--${tone ?? 'cyan'}`">
    <span>{{ label }}</span>
    <strong>{{ value }}</strong>
  </div>
</template>
