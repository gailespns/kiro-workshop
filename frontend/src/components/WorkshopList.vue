<template>
  <div class="workshop-list-container">
    <div class="page-header">
      <h2 class="page-title">
        <i class="bi bi-calendar-check"></i>
        Available Workshops
      </h2>
      <p class="page-subtitle">Discover and register for upcoming workshops</p>
    </div>

    <!-- Loading Indicator -->
    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p class="loading-text">Loading workshops...</p>
    </div>

    <!-- Error Message -->
    <div v-if="error" class="alert alert-danger">
      <div class="alert-content">
        <i class="bi bi-exclamation-triangle-fill"></i>
        <div>
          <strong>Connection Error</strong>
          <p>{{ error }}</p>
        </div>
      </div>
      <div class="alert-actions">
        <button class="btn btn-outline" @click="fetchWorkshops">
          <i class="bi bi-arrow-clockwise"></i>
          Retry
        </button>
      </div>
    </div>

    <!-- Workshop List Content -->
    <div v-if="!loading && !error" class="workshop-content">
      <!-- Filter and Search Controls -->
      <div class="controls-section">
        <div class="control-group">
          <label class="control-label">
            <i class="bi bi-funnel"></i>
            Filter by Status
          </label>
          <FilterBar 
            :currentFilter="statusFilter" 
            @filterChange="handleStatusFilterChange"
          />
        </div>
        <div class="control-group">
          <label class="control-label">
            <i class="bi bi-search"></i>
            Search Workshops
          </label>
          <SearchBox 
            :modelValue="searchQuery" 
            @update="handleSearchChange"
          />
        </div>
      </div>

      <!-- Results Count -->
      <div class="results-info">
        <p class="results-count">
          <i class="bi bi-list-check"></i>
          Showing <strong>{{ filteredWorkshops.length }}</strong> 
          {{ filteredWorkshops.length === 1 ? 'workshop' : 'workshops' }}
        </p>
      </div>

      <!-- Workshop Cards -->
      <transition-group name="list" tag="div" class="workshop-grid">
        <div 
          v-for="workshop in filteredWorkshops" 
          :key="workshop.id"
          class="workshop-item"
        >
          <WorkshopCard 
            :workshop="workshop" 
            @viewDetails="handleViewDetails"
          />
        </div>
      </transition-group>

      <!-- Empty State -->
      <div v-if="filteredWorkshops.length === 0" class="empty-state">
        <div class="empty-icon">
          <i class="bi bi-inbox"></i>
        </div>
        <h3 class="empty-title">No Workshops Found</h3>
        <p class="empty-text">
          {{ searchQuery ? 'Try adjusting your search or filters' : 'No workshops match your current filters' }}
        </p>
        <button v-if="statusFilter !== 'all' || searchQuery" class="btn btn-primary" @click="clearFilters">
          <i class="bi bi-x-circle"></i>
          Clear Filters
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import workshopService from '../api/workshopService.js';
import FilterBar from './FilterBar.vue';
import SearchBox from './SearchBox.vue';
import WorkshopCard from './WorkshopCard.vue';

// Define emits
const emit = defineEmits(['viewDetails']);

// Reactive state
const workshops = ref([]);
const loading = ref(false);
const error = ref(null);
const statusFilter = ref('all');
const searchQuery = ref('');

// Computed property for filtered workshops
const filteredWorkshops = computed(() => {
  let result = workshops.value;

  // Apply status filter
  if (statusFilter.value !== 'all') {
    result = result.filter(workshop => workshop.status === statusFilter.value);
  }

  // Apply search query (case-insensitive, searches title and description)
  if (searchQuery.value.trim()) {
    const query = searchQuery.value.toLowerCase();
    result = result.filter(workshop => {
      const title = (workshop.title || '').toLowerCase();
      const description = (workshop.description || '').toLowerCase();
      const instructor = (workshop.instructor || '').toLowerCase();
      return title.includes(query) || description.includes(query) || instructor.includes(query);
    });
  }

  return result;
});

// Fetch workshops from API
const fetchWorkshops = async () => {
  loading.value = true;
  error.value = null;
  
  try {
    const data = await workshopService.getWorkshops();
    workshops.value = data;
  } catch (err) {
    error.value = err.message || 'Unable to connect to server. Please check if the backend is running on port 3535.';
    console.error('Error fetching workshops:', err);
  } finally {
    loading.value = false;
  }
};

// Handle status filter change
const handleStatusFilterChange = (status) => {
  statusFilter.value = status;
};

// Handle search query change
const handleSearchChange = (query) => {
  searchQuery.value = query;
};

// Clear all filters
const clearFilters = () => {
  statusFilter.value = 'all';
  searchQuery.value = '';
};

// Handle view details event from WorkshopCard
const handleViewDetails = (workshopId) => {
  emit('viewDetails', workshopId);
};

// Fetch workshops on component mount
onMounted(() => {
  fetchWorkshops();
});
</script>

<style scoped>
.workshop-list-container {
  animation: fadeIn 0.5s ease-out;
}

.page-header {
  text-align: center;
  margin-bottom: 3rem;
  animation: slideUp 0.6s ease-out;
}

.page-title {
  font-size: 2.5rem;
  font-weight: 700;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 0.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 1rem;
}

.page-title i {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-size: 2.5rem;
}

.page-subtitle {
  font-size: 1.125rem;
  color: var(--text-secondary);
  margin: 0;
}

/* Loading State */
.loading-state {
  text-align: center;
  padding: 4rem 2rem;
  animation: fadeIn 0.3s ease-out;
}

.spinner {
  margin: 0 auto 1.5rem;
}

.loading-text {
  font-size: 1.125rem;
  color: var(--text-secondary);
  margin: 0;
}

/* Alert Styles */
.alert {
  animation: slideIn 0.3s ease-out;
}

.alert-content {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  margin-bottom: 1rem;
}

.alert-content i {
  font-size: 1.5rem;
  flex-shrink: 0;
}

.alert-content p {
  margin: 0.25rem 0 0;
  font-size: 0.9375rem;
}

.alert-actions {
  display: flex;
  gap: 0.75rem;
}

/* Controls Section */
.workshop-content {
  animation: fadeIn 0.5s ease-out;
}

.controls-section {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
  animation: slideUp 0.6s ease-out 0.1s both;
}

.control-group {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.control-label {
  font-weight: 600;
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.9375rem;
}

.control-label i {
  color: var(--primary-color);
}

/* Results Info */
.results-info {
  margin-bottom: 1.5rem;
  animation: slideUp 0.6s ease-out 0.2s both;
}

.results-count {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: var(--text-secondary);
  font-size: 0.9375rem;
  margin: 0;
}

.results-count i {
  color: var(--primary-color);
}

.results-count strong {
  color: var(--text-primary);
}

/* Workshop Grid */
.workshop-grid {
  display: grid;
  gap: 1.5rem;
  animation: slideUp 0.6s ease-out 0.3s both;
}

.workshop-item {
  transition: all 0.3s ease;
}

/* List Transitions */
.list-enter-active,
.list-leave-active {
  transition: all 0.3s ease;
}

.list-enter-from {
  opacity: 0;
  transform: translateY(30px);
}

.list-leave-to {
  opacity: 0;
  transform: translateX(-30px);
}

.list-move {
  transition: transform 0.3s ease;
}

/* Empty State */
.empty-state {
  text-align: center;
  padding: 4rem 2rem;
  animation: fadeIn 0.5s ease-out;
}

.empty-icon {
  font-size: 5rem;
  color: var(--text-light);
  margin-bottom: 1.5rem;
  animation: pulse 2s ease-in-out infinite;
}

.empty-title {
  font-size: 1.75rem;
  color: var(--text-primary);
  margin-bottom: 0.75rem;
}

.empty-text {
  font-size: 1.125rem;
  color: var(--text-secondary);
  margin-bottom: 2rem;
}

/* Responsive Design */
@media (max-width: 768px) {
  .page-title {
    font-size: 2rem;
  }

  .page-title i {
    font-size: 2rem;
  }

  .controls-section {
    grid-template-columns: 1fr;
    gap: 1rem;
  }

  .empty-icon {
    font-size: 4rem;
  }

  .empty-title {
    font-size: 1.5rem;
  }
}

@media (max-width: 480px) {
  .page-header {
    margin-bottom: 2rem;
  }

  .page-title {
    font-size: 1.75rem;
    flex-direction: column;
    gap: 0.5rem;
  }

  .page-subtitle {
    font-size: 1rem;
  }
}
</style>
