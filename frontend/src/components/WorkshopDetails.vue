<template>
  <div class="workshop-details-container">
    <!-- Loading State -->
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
      <p class="mt-3 text-muted">Loading workshop details...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="alert alert-danger alert-dismissible fade show" role="alert">
      <strong>Error:</strong> {{ error }}
      <div class="mt-2">
        <button type="button" class="btn btn-sm btn-outline-danger me-2" @click="fetchWorkshopDetails">
          Retry
        </button>
        <button type="button" class="btn-close" @click="error = null" aria-label="Close"></button>
      </div>
    </div>

    <!-- Workshop Details -->
    <div v-else-if="workshop" class="workshop-details">
      <!-- Back Button -->
      <button class="btn btn-outline-secondary mb-4" @click="handleBackToList">
        <i class="bi bi-arrow-left"></i> Back to List
      </button>

      <!-- Workshop Header -->
      <div class="card mb-4">
        <div class="card-body">
          <div class="d-flex justify-content-between align-items-start mb-3">
            <h2 class="card-title mb-0">{{ workshop.title }}</h2>
            <span class="badge" :class="statusBadgeClass">
              {{ workshop.status }}
            </span>
          </div>

          <p v-if="workshop.description" class="card-text lead">
            {{ workshop.description }}
          </p>

          <!-- Workshop Information Grid -->
          <div class="row mt-4">
            <div class="col-md-6">
              <div class="info-item mb-3">
                <strong>Date:</strong> {{ workshop.date }}
              </div>
              <div class="info-item mb-3">
                <strong>Time:</strong> {{ workshop.time }}
              </div>
              <div class="info-item mb-3" v-if="workshop.duration">
                <strong>Duration:</strong> {{ workshop.duration }} minutes
              </div>
              <div class="info-item mb-3" v-if="workshop.location">
                <strong>Location:</strong> {{ workshop.location }}
              </div>
            </div>
            <div class="col-md-6">
              <div class="info-item mb-3" v-if="workshop.instructor">
                <strong>Instructor:</strong> {{ workshop.instructor }}
              </div>
              <div class="info-item mb-3" v-if="workshop.delivery_mode">
                <strong>Delivery Mode:</strong> 
                <span class="text-capitalize">{{ workshop.delivery_mode }}</span>
              </div>
              <div class="info-item mb-3">
                <strong>Capacity:</strong> {{ workshop.capacity }}
              </div>
              <div class="info-item mb-3">
                <strong>Available Spots:</strong>
                <span :class="availableSpots === 0 ? 'text-danger fw-bold' : 'text-success'">
                  {{ availableSpots === 0 ? 'Full' : availableSpots }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Registration Section -->
      <div v-if="showRegisterButton" class="card">
        <div class="card-body">
          <h4 class="card-title mb-4">Register for this Workshop</h4>

          <!-- Registration Success Message -->
          <div v-if="registrationSuccess" class="alert alert-success alert-dismissible fade show" role="alert">
            <strong>Success!</strong> You have been successfully registered for this workshop.
            <button type="button" class="btn-close" @click="registrationSuccess = false" aria-label="Close"></button>
          </div>

          <!-- Registration Error Message -->
          <div v-if="registrationError" class="alert alert-danger alert-dismissible fade show" role="alert">
            <strong>Error:</strong> {{ registrationError }}
            <div class="mt-2">
              <button type="button" class="btn btn-sm btn-outline-danger me-2" @click="handleRegisterSubmit">
                Retry
              </button>
              <button type="button" class="btn-close" @click="registrationError = null" aria-label="Close"></button>
            </div>
          </div>

          <!-- Registration Form -->
          <form v-if="!registrationSuccess" @submit.prevent="handleRegisterSubmit">
            <div class="mb-3">
              <label for="participant_name" class="form-label">Name</label>
              <input
                type="text"
                class="form-control"
                id="participant_name"
                v-model="registrationForm.participant_name"
                required
                :disabled="submitting"
              />
            </div>
            <div class="mb-3">
              <label for="participant_email" class="form-label">Email</label>
              <input
                type="email"
                class="form-control"
                id="participant_email"
                v-model="registrationForm.participant_email"
                required
                :disabled="submitting"
              />
            </div>
            <button
              type="submit"
              class="btn btn-primary"
              :disabled="submitting || availableSpots === 0"
            >
              <span v-if="submitting" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
              {{ submitting ? 'Registering...' : (availableSpots === 0 ? 'Workshop Full' : 'Register') }}
            </button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import workshopService from '../api/workshopService.js';

const props = defineProps({
  workshopId: {
    type: String,
    required: true
  }
});

const emit = defineEmits(['backToList']);

// Reactive state
const workshop = ref(null);
const loading = ref(false);
const error = ref(null);
const registrationForm = ref({
  participant_name: '',
  participant_email: ''
});
const submitting = ref(false);
const registrationError = ref(null);
const registrationSuccess = ref(false);

// Computed properties
const availableSpots = computed(() => {
  if (!workshop.value) return 0;
  const capacity = workshop.value.capacity || 0;
  const registered = workshop.value.registered_count || 0;
  return Math.max(0, capacity - registered);
});

const statusBadgeClass = computed(() => {
  if (!workshop.value) return 'bg-secondary';
  const status = workshop.value.status;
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

const showRegisterButton = computed(() => {
  if (!workshop.value) return false;
  const status = workshop.value.status;
  const signupsEnabled = workshop.value.signups_enabled;
  
  // Show button only when status is "pending" AND signups are enabled
  return status === 'pending' && signupsEnabled === true;
});

// Methods
const fetchWorkshopDetails = async () => {
  loading.value = true;
  error.value = null;
  
  try {
    workshop.value = await workshopService.getWorkshop(props.workshopId);
  } catch (err) {
    error.value = err.message || 'Failed to load workshop details';
  } finally {
    loading.value = false;
  }
};

const handleRegisterSubmit = async () => {
  submitting.value = true;
  registrationError.value = null;
  registrationSuccess.value = false;
  
  try {
    await workshopService.registerForWorkshop(props.workshopId, {
      participant_name: registrationForm.value.participant_name,
      participant_email: registrationForm.value.participant_email
    });
    
    registrationSuccess.value = true;
    
    // Reset form
    registrationForm.value.participant_name = '';
    registrationForm.value.participant_email = '';
    
    // Refresh workshop details to update available spots
    await fetchWorkshopDetails();
  } catch (err) {
    registrationError.value = err.message || 'Failed to register for workshop';
  } finally {
    submitting.value = false;
  }
};

const handleBackToList = () => {
  emit('backToList');
};

// Lifecycle hooks
onMounted(() => {
  fetchWorkshopDetails();
});
</script>

<style scoped>
.workshop-details-container {
  max-width: 900px;
  margin: 0 auto;
  padding: 2rem 1rem;
}

.card {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  border: none;
}

.card-title {
  color: #333;
  font-weight: 600;
}

.badge {
  font-size: 0.9rem;
  padding: 0.5rem 1rem;
  text-transform: capitalize;
}

.info-item {
  font-size: 1rem;
}

.info-item strong {
  color: #555;
  margin-right: 0.5rem;
}

.lead {
  font-size: 1.1rem;
  color: #666;
}

.btn-outline-secondary {
  border-width: 2px;
}

.btn-outline-secondary:hover {
  transform: translateX(-2px);
  transition: transform 0.2s;
}

.spinner-border {
  width: 3rem;
  height: 3rem;
}

.alert {
  border-radius: 0.5rem;
}

form .form-label {
  font-weight: 500;
  color: #555;
}

form .form-control {
  border-radius: 0.375rem;
  border: 1px solid #ced4da;
  padding: 0.75rem;
}

form .form-control:focus {
  border-color: #0d6efd;
  box-shadow: 0 0 0 0.25rem rgba(13, 110, 253, 0.25);
}

.btn-primary:disabled {
  cursor: not-allowed;
}
</style>
