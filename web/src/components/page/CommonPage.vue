<template>
  <AppPage :show-footer="showFooter">
    <header v-if="showHeader" mb-15 min-h-45 flex items-center :class="titleCenter ? 'justify-center px-15' : 'justify-between px-15'">
      <slot v-if="$slots.header" name="header" />
      <template v-else>
        <div v-if="titleCenter" class="flex-1 text-center">
          <h2 text-22 font-normal text-hex-333 dark:text-hex-ccc>{{ title || route.meta?.title }}</h2>
        </div>
        <template v-else>
          <h2 text-22 font-normal text-hex-333 dark:text-hex-ccc>{{ title || route.meta?.title }}</h2>
          <slot name="action" />
        </template>
      </template>
    </header>

    <n-card flex-1 rounded-10>
      <slot />
    </n-card>
  </AppPage>
</template>

<script setup>
defineProps({
  showFooter: {
    type: Boolean,
    default: false,
  },
  showHeader: {
    type: Boolean,
    default: true,
  },
  title: {
    type: String,
    default: undefined,
  },
  titleCenter: {
    type: Boolean,
    default: false,
  },
})
const route = useRoute()
</script>
