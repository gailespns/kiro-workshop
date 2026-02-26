<template>
  <div class="container mt-4">
    <h1 class="mb-4">Workshop Management</h1>

    <!-- Loading Indicator -->
    <div v-if="loading" class="text-center my-5">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
      <p class="mt-2">Loading workshops...</p>
    </div>

    <!-- Error Message -->
    <div v-if="error" class="alert alert-danger alert-dismissible fade show" role="alert">
      <strong>Error:</strong> {{ error }}
      <div class="mt-2">
        <button type="button" class="btn btn-sm btn-outline-danger me-2" @click="fetchWorkshops">
          Retry
        </button>
        <button type="button" class="btn-close" @click="error = null" aria-label="Close"></button>
      </div>
    </div>

    <!-- Workshop List Content -->
    <div v-if="!loading">
      <!-- Filter and Search Controls -->
      <div class="row mb-4">
        <div class="col-md-6 mb-3 mb-md-0">
          <FilterBar 
            :currentFilter="statusFilter" 
            @filterChange="handleStatusFilterChange"
          />
        </div>
        <div class="col-md-6">
          <SearchBox 
            :modelValue="searchQuery" 
            @update="handleSearchChange"
          />
        </div>
      </div>

      <!-- Workshop Cards -->
      <div v-if="filteredWorkshops.length > 0" class="row">
        <div 
          v-for="workshop in filteredWorkshops" 
          :key="workshop.id"
          class="col-12 mb-3"
        >
          <WorkshopCard 
            :workshop="workshop" 
            @viewDetails="handleViewDetails"
          />
        </div>
      </div>

      <!-- Empty State -->
      <div v-else class="alert alert-info text-center">
        <p class="mb-0">No workshops found matching your criteria.</p>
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
      return title.includes(query) || description.includes(query);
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
    error.value = err.message || 'Failed to load workshops';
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
.container {
  max-width: 1200px;
}

.spinner-border {
  width: 3rem;
  height: 3rem;
}
</style>
