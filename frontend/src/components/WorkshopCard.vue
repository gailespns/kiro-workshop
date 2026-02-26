<template>
  <div class="card workshop-card" @click="$emit('viewDetails', workshop.id)" style="cursor: pointer;">
    <div class="card-body">
      <div class="d-flex justify-content-between align-items-start mb-2">
        <h5 class="card-title mb-0">{{ workshop.title }}</h5>
        <span class="badge" :class="statusBadgeClass">
          {{ workshop.status }}
        </span>
      </div>
      
      <p v-if="workshop.description" class="card-text text-muted">
        {{ workshop.description }}
      </p>
      
      <div class="workshop-details mt-3">
        <div class="row">
          <div class="col-md-6">
            <p class="mb-1">
              <strong>Date:</strong> {{ workshop.date }}
            </p>
            <p class="mb-1">
              <strong>Time:</strong> {{ workshop.time }}
            </p>
            <p class="mb-1" v-if="workshop.location">
              <strong>Location:</strong> {{ workshop.location }}
            </p>
          </div>
          <div class="col-md-6">
            <p class="mb-1" v-if="workshop.instructor">
              <strong>Instructor:</strong> {{ workshop.instructor }}
            </p>
            <p class="mb-1">
              <strong>Capacity:</strong> {{ workshop.capacity }}
            </p>
            <p class="mb-1">
              <strong>Available Spots:</strong> 
              <span :class="availableSpots === 0 ? 'text-danger fw-bold' : 'text-success'">
                {{ availableSpots === 0 ? 'Full' : availableSpots }}
              </span>
            </p>
          </div>
        </div>
      </div>
      
      <div class="mt-3" v-if="showRegisterButton">
        <button 
          class="btn btn-primary"
          :disabled="availableSpots === 0"
          @click.stop="$emit('register', workshop.id)"
        >
          {{ availableSpots === 0 ? 'Workshop Full' : 'Register' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  workshop: {
    type: Object,
    required: true
  }
});

defineEmits(['viewDetails', 'register']);

// Calculate available spots (capacity - registered count)
// Note: For now, we assume no registrations. This will be updated when registration data is available.
const availableSpots = computed(() => {
  const capacity = props.workshop.capacity || 0;
  const registered = props.workshop.registered_count || 0;
  return Math.max(0, capacity - registered);
});

// Determine status badge class based on workshop status
const statusBadgeClass = computed(() => {
  const status = props.workshop.status;
  switch (status) {
    case 'pending':
      return 'bg-primary';
    case 'ongoing':
      return 'bg-success';
    case 'completed':
      return 'bg-secondary';
    default:
      return 'bg-secondary';
  }
});

// Determine if registration button should be shown
const showRegisterButton = computed(() => {
  const status = props.workshop.status;
  const signupsEnabled = props.workshop.signups_enabled;
  
  // Show button only when status is "pending" AND signups are enabled
  return status === 'pending' && signupsEnabled === true;
});
</script>

<style scoped>
.workshop-card {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: transform 0.2s, box-shadow 0.2s;
}

.workshop-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.card-title {
  color: #333;
  font-weight: 600;
}

.badge {
  font-size: 0.85rem;
  padding: 0.4rem 0.8rem;
  text-transform: capitalize;
}

.workshop-details p {
  font-size: 0.95rem;
}

.btn-primary:disabled {
  cursor: not-allowed;
}
</style>
