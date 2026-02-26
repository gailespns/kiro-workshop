<script setup>
import { ref } from 'vue';
import WorkshopList from './components/WorkshopList.vue';
import WorkshopDetails from './components/WorkshopDetails.vue';

// Navigation state
const currentView = ref('list'); // 'list' or 'details'
const selectedWorkshopId = ref(null);

// Handle navigation to workshop details
const handleViewDetails = (workshopId) => {
  selectedWorkshopId.value = workshopId;
  currentView.value = 'details';
};

// Handle navigation back to list
const handleBackToList = () => {
  currentView.value = 'list';
  selectedWorkshopId.value = null;
};
</script>

<template>
  <div class="container">
    <!-- Workshop List View -->
    <WorkshopList 
      v-if="currentView === 'list'"
      @viewDetails="handleViewDetails"
    />
    
    <!-- Workshop Details View -->
    <WorkshopDetails 
      v-else-if="currentView === 'details' && selectedWorkshopId"
      :workshopId="selectedWorkshopId"
      @backToList="handleBackToList"
    />
  </div>
</template>

<style scoped>
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 1rem;
}
</style>
