<script setup lang="ts">
defineProps<{
  title: string
  subtitle?: string
}>()
</script>

<template>
  <section class="panel-shell">
    <div class="panel-shell__header">
      <div>
        <h2>{{ title }}</h2>
        <span v-if="subtitle">{{ subtitle }}</span>
      </div>
      <slot name="action" />
    </div>
    <div class="panel-shell__body">
      <slot />
    </div>
  </section>
</template>
