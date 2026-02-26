<template>
  <div class="workshop-details-container">
    <!-- Loading State -->
    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p class="loading-text">Loading workshop details...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="alert alert-danger">
      <div class="alert-content">
        <i class="bi bi-exclamation-triangle-fill"></i>
        <div>
          <strong>Error Loading Workshop</strong>
          <p>{{ error }}</p>
        </div>
      </div>
      <div class="alert-actions">
        <button class="btn btn-outline" @click="fetchWorkshopDetails">
          <i class="bi bi-arrow-clockwise"></i>
          Retry
        </button>
      </div>
    </div>

    <!-- Workshop Details -->
    <div v-else-if="workshop" class="workshop-details">
      <!-- Back Button -->
      <button class="btn-back" @click="handleBackToList">
        <i class="bi bi-arrow-left"></i>
        <span>Back to Workshops</span>
      </button>

      <!-- Workshop Header Card -->
      <div class="details-card header-card">
        <div class="card-header-section">
          <div class="title-section">
            <h2 class="workshop-title">{{ workshop.title }}</h2>
            <span class="badge" :class="statusBadgeClass">
              <i :class="statusIcon"></i>
              {{ workshop.status }}
            </span>
          </div>

          <p v-if="workshop.description" class="workshop-description">
            {{ workshop.description }}
          </p>
        </div>

        <!-- Workshop Information Grid -->
        <div class="info-grid">
          <div class="info-card">
            <div class="info-icon">
              <i class="bi bi-calendar3"></i>
            </div>
            <div class="info-content">
              <span class="info-label">Date</span>
              <span class="info-value">{{ formatDate(workshop.date) }}</span>
            </div>
          </div>

          <div class="info-card">
            <div class="info-icon">
              <i class="bi bi-clock"></i>
            </div>
            <div class="info-content">
              <span class="info-label">Time</span>
              <span class="info-value">{{ workshop.time }}</span>
            </div>
          </div>

          <div class="info-card" v-if="workshop.duration">
            <div class="info-icon">
              <i class="bi bi-hourglass-split"></i>
            </div>
            <div class="info-content">
              <span class="info-label">Duration</span>
              <span class="info-value">{{ workshop.duration }} minutes</span>
            </div>
          </div>

          <div class="info-card" v-if="workshop.location">
            <div class="info-icon">
              <i class="bi bi-geo-alt"></i>
            </div>
            <div class="info-content">
              <span class="info-label">Location</span>
              <span class="info-value">{{ workshop.location }}</span>
            </div>
          </div>

          <div class="info-card" v-if="workshop.instructor">
            <div class="info-icon">
              <i class="bi bi-person-badge"></i>
            </div>
            <div class="info-content">
              <span class="info-label">Instructor</span>
              <span class="info-value">{{ workshop.instructor }}</span>
            </div>
          </div>

          <div class="info-card" v-if="workshop.delivery_mode">
            <div class="info-icon">
              <i class="bi bi-laptop"></i>
            </div>
            <div class="info-content">
              <span class="info-label">Delivery Mode</span>
              <span class="info-value text-capitalize">{{ workshop.delivery_mode }}</span>
            </div>
          </div>

          <div class="info-card">
            <div class="info-icon">
              <i class="bi bi-people"></i>
            </div>
            <div class="info-content">
              <span class="info-label">Capacity</span>
              <span class="info-value">{{ workshop.capacity }} participants</span>
            </div>
          </div>

          <div class="info-card" :class="spotsClass">
            <div class="info-icon">
              <i :class="spotsIcon"></i>
            </div>
            <div class="info-content">
              <span class="info-label">Available Spots</span>
              <span class="info-value">
                {{ availableSpots === 0 ? 'Workshop Full' : `${availableSpots} spots remaining` }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- Registration Section -->
      <div v-if="showRegisterButton" class="details-card registration-card">
        <div class="registration-header">
          <h3 class="registration-title">
            <i class="bi bi-pencil-square"></i>
            Register for this Workshop
          </h3>
          <p class="registration-subtitle">Fill out the form below to secure your spot</p>
        </div>

        <!-- Registration Success Message -->
        <transition name="slide">
          <div v-if="registrationSuccess" class="alert alert-success">
            <div class="alert-content">
              <i class="bi bi-check-circle-fill"></i>
              <div>
                <strong>Registration Successful!</strong>
                <p>You have been successfully registered for this workshop. Check your email for confirmation.</p>
              </div>
            </div>
          </div>
        </transition>

        <!-- Registration Error Message -->
        <transition name="slide">
          <div v-if="registrationError" class="alert alert-danger">
            <div class="alert-content">
              <i class="bi bi-exclamation-triangle-fill"></i>
              <div>
                <strong>Registration Failed</strong>
                <p>{{ registrationError }}</p>
              </div>
            </div>
            <div class="alert-actions">
              <button class="btn btn-outline" @click="handleRegisterSubmit">
                <i class="bi bi-arrow-clockwise"></i>
                Retry
              </button>
            </div>
          </div>
        </transition>

        <!-- Registration Form -->
        <form v-if="!registrationSuccess" @submit.prevent="handleRegisterSubmit" class="registration-form">
          <div class="form-group">
            <label for="participant_name" class="form-label">
              <i class="bi bi-person"></i>
              Full Name
            </label>
            <input
              type="text"
              class="form-input"
              id="participant_name"
              v-model="registrationForm.participant_name"
              placeholder="Enter your full name"
              required
              :disabled="submitting"
            />
          </div>

          <div class="form-group">
            <label for="participant_email" class="form-label">
              <i class="bi bi-envelope"></i>
              Email Address
            </label>
            <input
              type="email"
              class="form-input"
              id="participant_email"
              v-model="registrationForm.participant_email"
              placeholder="Enter your email address"
              required
              :disabled="submitting"
            />
          </div>

          <button
            type="submit"
            class="btn btn-primary btn-submit"
            :disabled="submitting || availableSpots === 0"
          >
            <span v-if="submitting" class="spinner-small"></span>
            <i v-else class="bi bi-check-circle"></i>
            {{ submitting ? 'Registering...' : (availableSpots === 0 ? 'Workshop Full' : 'Complete Registration') }}
          </button>
        </form>
      </div>

      <!-- Workshop Full Message -->
      <div v-else-if="workshop.status === 'pending' && availableSpots === 0" class="details-card info-message">
        <i class="bi bi-info-circle"></i>
        <div>
          <h4>Workshop Full</h4>
          <p>This workshop has reached its maximum capacity. Please check back later or explore other workshops.</p>
        </div>
      </div>

      <!-- Signups Disabled Message -->
      <div v-else-if="workshop.status === 'pending' && !workshop.signups_enabled" class="details-card info-message">
        <i class="bi bi-lock"></i>
        <div>
          <h4>Registration Not Available</h4>
          <p>Registration for this workshop is currently closed.</p>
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
  if (!workshop.value) return 'badge-secondary';
  const status = workshop.value.status;
  switch (status) {
    case 'pending':
      return 'badge-primary';
    case 'ongoing':
      return 'badge-success';
    case 'completed':
      return 'badge-secondary';
    default:
      return 'badge-secondary';
  }
});

const statusIcon = computed(() => {
  if (!workshop.value) return 'bi bi-circle';
  const status = workshop.value.status;
  switch (status) {
    case 'pending':
      return 'bi bi-hourglass-split';
    case 'ongoing':
      return 'bi bi-play-circle';
    case 'completed':
      return 'bi bi-check-circle';
    default:
      return 'bi bi-circle';
  }
});

const spotsClass = computed(() => {
  if (availableSpots.value === 0) return 'spots-full';
  if (availableSpots.value <= 5) return 'spots-low';
  return 'spots-available';
});

const spotsIcon = computed(() => {
  if (availableSpots.value === 0) return 'bi bi-x-circle-fill';
  if (availableSpots.value <= 5) return 'bi bi-exclamation-circle-fill';
  return 'bi bi-check-circle-fill';
});

const showRegisterButton = computed(() => {
  if (!workshop.value) return false;
  const status = workshop.value.status;
  const signupsEnabled = workshop.value.signups_enabled;
  return status === 'pending' && signupsEnabled === true && availableSpots.value > 0;
});

// Methods
const fetchWorkshopDetails = async () => {
  loading.value = true;
  error.value = null;
  
  try {
    workshop.value = await workshopService.getWorkshop(props.workshopId);
  } catch (err) {
    error.value = err.message || 'Unable to connect to server. Please check if the backend is running on port 3535.';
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
    registrationError.value = err.message || 'Failed to register for workshop. Please try again.';
  } finally {
    submitting.value = false;
  }
};

const handleBackToList = () => {
  emit('backToList');
};

const formatDate = (dateString) => {
  if (!dateString) return '';
  try {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
      weekday: 'long', 
      year: 'numeric', 
      month: 'long', 
      day: 'numeric' 
    });
  } catch {
    return dateString;
  }
};

// Lifecycle hooks
onMounted(() => {
  fetchWorkshopDetails();
});
</script>

<style scoped>
.workshop-details-container {
  animation: fadeIn 0.5s ease-out;
}

/* Loading State */
.loading-state {
  text-align: center;
  padding: 4rem 2rem;
}

.loading-text {
  font-size: 1.125rem;
  color: var(--text-secondary);
  margin-top: 1.5rem;
}

/* Alert Styles */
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
}

.alert-actions {
  display: flex;
  gap: 0.75rem;
}

/* Back Button */
.btn-back {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.75rem 1.25rem;
  background: white;
  border: 2px solid var(--border-color);
  border-radius: 0.75rem;
  color: var(--text-primary);
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  margin-bottom: 2rem;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.btn-back:hover {
  border-color: var(--primary-color);
  color: var(--primary-color);
  transform: translateX(-4px);
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.btn-back i {
  font-size: 1.125rem;
  transition: transform 0.3s ease;
}

.btn-back:hover i {
  transform: translateX(-2px);
}

/* Details Cards */
.details-card {
  background: white;
  border-radius: 1rem;
  padding: 2rem;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  margin-bottom: 2rem;
  animation: slideUp 0.6s ease-out;
  border: 1px solid var(--border-color);
}

.header-card {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
  border: 2px solid var(--primary-color);
}

/* Card Header Section */
.card-header-section {
  margin-bottom: 2rem;
}

.title-section {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1.5rem;
  margin-bottom: 1rem;
}

.workshop-title {
  font-size: 2rem;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
  flex: 1;
}

.workshop-description {
  font-size: 1.125rem;
  line-height: 1.7;
  color: var(--text-secondary);
  margin: 0;
}

/* Info Grid */
.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
}

.info-card {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: white;
  border-radius: 0.75rem;
  border: 2px solid var(--border-color);
  transition: all 0.3s ease;
}

.info-card:hover {
  border-color: var(--primary-color);
  transform: translateY(-2px);
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.info-icon {
  width: 3rem;
  height: 3rem;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 0.75rem;
  color: white;
  font-size: 1.5rem;
  flex-shrink: 0;
}

.info-content {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  flex: 1;
}

.info-label {
  font-size: 0.8125rem;
  color: var(--text-light);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.025em;
}

.info-value {
  font-size: 1rem;
  color: var(--text-primary);
  font-weight: 600;
}

.text-capitalize {
  text-transform: capitalize;
}

/* Spots Styling */
.spots-available .info-icon {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.spots-low .info-icon {
  background: linear-gradient(135deg, #feca57 0%, #ff9ff3 100%);
}

.spots-full .info-icon {
  background: linear-gradient(135deg, #f5576c 0%, #f093fb 100%);
}

/* Registration Card */
.registration-card {
  background: linear-gradient(135deg, rgba(74, 172, 254, 0.05) 0%, rgba(0, 242, 254, 0.05) 100%);
  border: 2px solid #4facfe;
}

.registration-header {
  text-align: center;
  margin-bottom: 2rem;
}

.registration-title {
  font-size: 1.75rem;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 0.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
}

.registration-title i {
  color: #4facfe;
}

.registration-subtitle {
  font-size: 1rem;
  color: var(--text-secondary);
  margin: 0;
}

/* Registration Form */
.registration-form {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.form-label {
  font-weight: 600;
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.9375rem;
}

.form-label i {
  color: var(--primary-color);
}

.form-input {
  padding: 0.875rem 1rem;
  border: 2px solid var(--border-color);
  border-radius: 0.5rem;
  font-size: 1rem;
  transition: all 0.3s ease;
  background: white;
}

.form-input:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
  outline: none;
}

.form-input:disabled {
  background: var(--bg-secondary);
  cursor: not-allowed;
}

.btn-submit {
  padding: 1rem 2rem;
  font-size: 1.125rem;
  margin-top: 0.5rem;
}

.spinner-small {
  display: inline-block;
  width: 1rem;
  height: 1rem;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

/* Info Message */
.info-message {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.05) 0%, rgba(118, 75, 162, 0.05) 100%);
  border: 2px solid var(--primary-color);
}

.info-message > i {
  font-size: 3rem;
  color: var(--primary-color);
  flex-shrink: 0;
}

.info-message h4 {
  margin: 0 0 0.5rem;
  color: var(--text-primary);
}

.info-message p {
  margin: 0;
  color: var(--text-secondary);
}

/* Transitions */
.slide-enter-active,
.slide-leave-active {
  transition: all 0.3s ease;
}

.slide-enter-from {
  opacity: 0;
  transform: translateY(-10px);
}

.slide-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* Responsive Design */
@media (max-width: 768px) {
  .details-card {
    padding: 1.5rem;
  }

  .workshop-title {
    font-size: 1.75rem;
  }

  .title-section {
    flex-direction: column;
    gap: 1rem;
  }

  .info-grid {
    grid-template-columns: 1fr;
  }

  .registration-title {
    font-size: 1.5rem;
  }
}

@media (max-width: 480px) {
  .details-card {
    padding: 1rem;
  }

  .workshop-title {
    font-size: 1.5rem;
  }

  .info-card {
    padding: 0.875rem;
  }

  .info-icon {
    width: 2.5rem;
    height: 2.5rem;
    font-size: 1.25rem;
  }

  .btn-back {
    width: 100%;
    justify-content: center;
  }
}
</style>
