<template>
  <div class="search-box">
    <div class="search-input-wrapper">
      <i class="bi bi-search search-icon"></i>
      <input 
        ref="searchInput"
        type="text" 
        class="search-input" 
        placeholder="Search by title, description, or instructor..."
        :value="localValue"
        @input="handleInput"
        @focus="isFocused = true"
        @blur="isFocused = false"
      />
      <button 
        v-if="localValue"
        class="clear-btn"
        @click="handleClear"
        type="button"
        aria-label="Clear search"
      >
        <i class="bi bi-x-circle-fill"></i>
      </button>
    </div>
    <transition name="fade">
      <div v-if="isFocused && localValue" class="search-hint">
        <i class="bi bi-lightbulb"></i>
        Press Enter to search or wait for auto-search
      </div>
    </transition>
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

// Local state
const localValue = ref(props.modelValue);
const debounceTimer = ref(null);
const isFocused = ref(false);
const searchInput = ref(null);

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

// Clear search
const handleClear = () => {
  localValue.value = '';
  emit('update', '');
  searchInput.value?.focus();
};
</script>

<style scoped>
.search-box {
  position: relative;
}

.search-input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
  background: white;
  border-radius: 0.75rem;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
  border: 2px solid transparent;
}

.search-input-wrapper:focus-within {
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
  border-color: var(--primary-color);
}

.search-input-wrapper:focus-within .search-icon {
  color: var(--primary-color);
  transform: scale(1.1);
}

.search-icon {
  position: absolute;
  left: 1rem;
  font-size: 1.125rem;
  color: var(--text-light);
  pointer-events: none;
  transition: all 0.3s ease;
  z-index: 1;
}

.search-input {
  width: 100%;
  padding: 0.875rem 3rem 0.875rem 3rem;
  border: none;
  border-radius: 0.75rem;
  font-size: 0.9375rem;
  background: transparent;
  color: var(--text-primary);
  transition: all 0.3s ease;
}

.search-input:focus {
  outline: none;
}

.search-input::placeholder {
  color: var(--text-light);
}

.clear-btn {
  position: absolute;
  right: 0.75rem;
  background: transparent;
  border: none;
  padding: 0.375rem;
  cursor: pointer;
  color: var(--text-light);
  font-size: 1.125rem;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: all 0.3s ease;
  z-index: 1;
}

.clear-btn:hover {
  color: var(--danger-color);
  background: rgba(245, 87, 108, 0.1);
  transform: rotate(90deg);
}

.clear-btn:active {
  transform: rotate(90deg) scale(0.9);
}

.search-hint {
  position: absolute;
  top: calc(100% + 0.5rem);
  left: 0;
  right: 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0.625rem 1rem;
  border-radius: 0.5rem;
  font-size: 0.8125rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  z-index: 10;
}

.search-hint i {
  font-size: 1rem;
  animation: pulse 2s ease-in-out infinite;
}

/* Fade Transition */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.fade-enter-from {
  opacity: 0;
  transform: translateY(-10px);
}

.fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* Responsive Design */
@media (max-width: 768px) {
  .search-input {
    padding: 0.75rem 2.75rem 0.75rem 2.75rem;
    font-size: 0.875rem;
  }

  .search-icon {
    left: 0.875rem;
    font-size: 1rem;
  }

  .clear-btn {
    right: 0.625rem;
    font-size: 1rem;
  }

  .search-hint {
    font-size: 0.75rem;
    padding: 0.5rem 0.875rem;
  }
}

@media (max-width: 480px) {
  .search-input::placeholder {
    font-size: 0.8125rem;
  }

  .search-hint {
    position: relative;
    top: 0;
    margin-top: 0.5rem;
  }
}
</style>
