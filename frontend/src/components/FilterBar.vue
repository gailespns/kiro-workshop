<template>
  <div class="btn-group w-100" role="group" aria-label="Workshop status filter">
    <button 
      type="button" 
      class="btn"
      :class="currentFilter === 'all' ? 'btn-primary' : 'btn-outline-primary'"
      @click="$emit('filterChange', 'all')"
    >
      All
    </button>
    <button 
      type="button" 
      class="btn"
      :class="currentFilter === 'pending' ? 'btn-primary' : 'btn-outline-primary'"
      @click="$emit('filterChange', 'pending')"
    >
      Pending
    </button>
    <button 
      type="button" 
      class="btn"
      :class="currentFilter === 'ongoing' ? 'btn-primary' : 'btn-outline-primary'"
      @click="$emit('filterChange', 'ongoing')"
    >
      Ongoing
    </button>
    <button 
      type="button" 
      class="btn"
      :class="currentFilter === 'completed' ? 'btn-primary' : 'btn-outline-primary'"
      @click="$emit('filterChange', 'completed')"
    >
      Completed
    </button>
  </div>
</template>

<script setup>
defineProps({
  currentFilter: {
    type: String,
    required: true,
    default: 'all'
  }
});

defineEmits(['filterChange']);
</script>

<style scoped>
.btn-group {
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
</style>
