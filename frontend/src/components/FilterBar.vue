<template>
  <div class="filter-bar">
    <button 
      v-for="filter in filters"
      :key="filter.value"
      type="button" 
      class="filter-btn"
      :class="{ active: currentFilter === filter.value }"
      @click="$emit('filterChange', filter.value)"
    >
      <i :class="filter.icon"></i>
      <span>{{ filter.label }}</span>
      <span v-if="currentFilter === filter.value" class="active-indicator"></span>
    </button>
  </div>
</template>

<script setup>
import { computed } from 'vue';

defineProps({
  currentFilter: {
    type: String,
    required: true,
    default: 'all'
  }
});

defineEmits(['filterChange']);

const filters = computed(() => [
  {
    value: 'all',
    label: 'All',
    icon: 'bi bi-grid'
  },
  {
    value: 'pending',
    label: 'Pending',
    icon: 'bi bi-hourglass-split'
  },
  {
    value: 'ongoing',
    label: 'Ongoing',
    icon: 'bi bi-play-circle'
  },
  {
    value: 'completed',
    label: 'Completed',
    icon: 'bi bi-check-circle'
  }
]);
</script>

<style scoped>
.filter-bar {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(100px, 1fr));
  gap: 0.5rem;
  background: white;
  padding: 0.5rem;
  border-radius: 0.75rem;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.filter-btn {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.375rem;
  padding: 0.875rem 1rem;
  border: 2px solid transparent;
  border-radius: 0.5rem;
  background: var(--bg-secondary);
  color: var(--text-secondary);
  font-weight: 600;
  font-size: 0.875rem;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  overflow: hidden;
}

.filter-btn::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  opacity: 0;
  transition: opacity 0.3s ease;
  z-index: 0;
}

.filter-btn > * {
  position: relative;
  z-index: 1;
}

.filter-btn i {
  font-size: 1.25rem;
  transition: transform 0.3s ease;
}

.filter-btn:hover:not(.active) {
  background: var(--bg-tertiary);
  border-color: var(--primary-color);
  color: var(--primary-color);
  transform: translateY(-2px);
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}

.filter-btn:hover:not(.active) i {
  transform: scale(1.1);
}

.filter-btn.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-color: transparent;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
  transform: translateY(-2px);
}

.filter-btn.active::before {
  opacity: 1;
}

.filter-btn.active i {
  animation: bounce 0.6s ease;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-4px);
  }
}

.active-indicator {
  position: absolute;
  bottom: 0.25rem;
  left: 50%;
  transform: translateX(-50%);
  width: 24px;
  height: 3px;
  background: white;
  border-radius: 2px;
  animation: slideIn 0.3s ease;
}

@keyframes slideIn {
  from {
    width: 0;
    opacity: 0;
  }
  to {
    width: 24px;
    opacity: 1;
  }
}

/* Responsive Design */
@media (max-width: 768px) {
  .filter-bar {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 480px) {
  .filter-btn {
    padding: 0.75rem 0.5rem;
    font-size: 0.8125rem;
  }

  .filter-btn i {
    font-size: 1.125rem;
  }

  .filter-btn span {
    font-size: 0.75rem;
  }
}
</style>
