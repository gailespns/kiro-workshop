<template>
  <div class="search-box">
    <input 
      type="text" 
      class="form-control" 
      placeholder="Search workshops by title or description..."
      :value="localValue"
      @input="handleInput"
    />
  </div>
</template>

<script setup>
import { ref, watch } from 'vue';

const props = defineProps({
  modelValue: {
    type: String,
    required: true,
    default: ''
  }
});

const emit = defineEmits(['update']);

// Local state for input value
const localValue = ref(props.modelValue);
const debounceTimer = ref(null);

// Watch for external changes to modelValue
watch(() => props.modelValue, (newValue) => {
  localValue.value = newValue;
});

// Debounced input handler (300ms delay)
const handleInput = (event) => {
  const value = event.target.value;
  localValue.value = value;
  
  // Clear existing timer
  if (debounceTimer.value) {
    clearTimeout(debounceTimer.value);
  }
  
  // Set new timer
  debounceTimer.value = setTimeout(() => {
    emit('update', value);
  }, 300);
};
</script>

<style scoped>
.search-box {
  position: relative;
}

.form-control {
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
</style>
