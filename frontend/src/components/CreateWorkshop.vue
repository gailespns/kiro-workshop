<template>
  <div class="create-workshop-container">
    <!-- Header -->
    <div class="page-header">
      <button class="btn-back" @click="handleCancel">
        <i class="bi bi-arrow-left"></i>
        <span>Back to Workshops</span>
      </button>
      
      <div class="header-content">
        <h2 class="page-title">
          <i class="bi bi-plus-circle"></i>
          Create New Workshop
        </h2>
        <p class="page-subtitle">Fill out the form below to create a new workshop</p>
      </div>
    </div>

    <!-- Success Message -->
    <transition name="slide">
      <div v-if="successMessage" class="alert alert-success">
        <div class="alert-content">
          <i class="bi bi-check-circle-fill"></i>
          <div>
            <strong>Success!</strong>
            <p>{{ successMessage }}</p>
          </div>
        </div>
      </div>
    </transition>

    <!-- Error Message -->
    <transition name="slide">
      <div v-if="errorMessage" class="alert alert-danger">
        <div class="alert-content">
          <i class="bi bi-exclamation-triangle-fill"></i>
          <div>
            <strong>Error</strong>
            <p>{{ errorMessage }}</p>
          </div>
        </div>
      </div>
    </transition>

    <!-- Create Workshop Form -->
    <div class="form-card">
      <form @submit.prevent="handleSubmit" class="workshop-form">
        <!-- Title -->
        <div class="form-group">
          <label for="title" class="form-label required">
            <i class="bi bi-card-heading"></i>
            Workshop Title
          </label>
          <input
            type="text"
            class="form-input"
            :class="{ 'input-error': errors.title }"
            id="title"
            v-model="form.title"
            placeholder="Enter workshop title"
            required
            :disabled="submitting"
            @input="clearError('title')"
          />
          <span v-if="errors.title" class="error-message">{{ errors.title }}</span>
        </div>

        <!-- Description -->
        <div class="form-group">
          <label for="description" class="form-label">
            <i class="bi bi-text-paragraph"></i>
            Description
          </label>
          <textarea
            class="form-input form-textarea"
            :class="{ 'input-error': errors.description }"
            id="description"
            v-model="form.description"
            placeholder="Enter workshop description (optional)"
            rows="4"
            :disabled="submitting"
            @input="clearError('description')"
          ></textarea>
          <span v-if="errors.description" class="error-message">{{ errors.description }}</span>
        </div>

        <!-- Date and Time Row -->
        <div class="form-row">
          <div class="form-group">
            <label for="date" class="form-label required">
              <i class="bi bi-calendar3"></i>
              Date
            </label>
            <input
              type="date"
              class="form-input"
              :class="{ 'input-error': errors.date }"
              id="date"
              v-model="form.date"
              required
              :disabled="submitting"
              @input="clearError('date')"
            />
            <span v-if="errors.date" class="error-message">{{ errors.date }}</span>
          </div>

          <div class="form-group">
            <label for="time" class="form-label required">
              <i class="bi bi-clock"></i>
              Time
            </label>
            <input
              type="time"
              class="form-input"
              :class="{ 'input-error': errors.time }"
              id="time"
              v-model="form.time"
              required
              :disabled="submitting"
              @input="clearError('time')"
            />
            <span v-if="errors.time" class="error-message">{{ errors.time }}</span>
          </div>
        </div>

        <!-- Duration and Capacity Row -->
        <div class="form-row">
          <div class="form-group">
            <label for="duration" class="form-label required">
              <i class="bi bi-hourglass-split"></i>
              Duration (minutes)
            </label>
            <input
              type="number"
              class="form-input"
              :class="{ 'input-error': errors.duration }"
              id="duration"
              v-model.number="form.duration"
              placeholder="e.g., 120"
              min="1"
              required
              :disabled="submitting"
              @input="clearError('duration')"
            />
            <span v-if="errors.duration" class="error-message">{{ errors.duration }}</span>
          </div>

          <div class="form-group">
            <label for="capacity" class="form-label required">
              <i class="bi bi-people"></i>
              Capacity
            </label>
            <input
              type="number"
              class="form-input"
              :class="{ 'input-error': errors.capacity }"
              id="capacity"
              v-model.number="form.capacity"
              placeholder="e.g., 30"
              min="1"
              required
              :disabled="submitting"
              @input="clearError('capacity')"
            />
            <span v-if="errors.capacity" class="error-message">{{ errors.capacity }}</span>
          </div>
        </div>

        <!-- Location -->
        <div class="form-group">
          <label for="location" class="form-label">
            <i class="bi bi-geo-alt"></i>
            Location
          </label>
          <input
            type="text"
            class="form-input"
            :class="{ 'input-error': errors.location }"
            id="location"
            v-model="form.location"
            placeholder="Enter workshop location (optional)"
            :disabled="submitting"
            @input="clearError('location')"
          />
          <span v-if="errors.location" class="error-message">{{ errors.location }}</span>
        </div>

        <!-- Instructor -->
        <div class="form-group">
          <label for="instructor" class="form-label">
            <i class="bi bi-person-badge"></i>
            Instructor
          </label>
          <input
            type="text"
            class="form-input"
            :class="{ 'input-error': errors.instructor }"
            id="instructor"
            v-model="form.instructor"
            placeholder="Enter instructor name (optional)"
            :disabled="submitting"
            @input="clearError('instructor')"
          />
          <span v-if="errors.instructor" class="error-message">{{ errors.instructor }}</span>
        </div>

        <!-- Delivery Mode -->
        <div class="form-group">
          <label for="delivery_mode" class="form-label required">
            <i class="bi bi-laptop"></i>
            Delivery Mode
          </label>
          <select
            class="form-input form-select"
            :class="{ 'input-error': errors.delivery_mode }"
            id="delivery_mode"
            v-model="form.delivery_mode"
            required
            :disabled="submitting"
            @change="clearError('delivery_mode')"
          >
            <option value="">Select delivery mode</option>
            <option value="online">Online</option>
            <option value="face-to-face">Face-to-Face</option>
            <option value="hybrid">Hybrid</option>
          </select>
          <span v-if="errors.delivery_mode" class="error-message">{{ errors.delivery_mode }}</span>
        </div>

        <!-- Form Actions -->
        <div class="form-actions">
          <button
            type="button"
            class="btn btn-outline btn-cancel"
            @click="handleCancel"
            :disabled="submitting"
          >
            <i class="bi bi-x-circle"></i>
            Cancel
          </button>
          
          <button
            type="submit"
            class="btn btn-primary btn-submit"
            :disabled="submitting"
          >
            <span v-if="submitting" class="spinner-small"></span>
            <i v-else class="bi bi-check-circle"></i>
            {{ submitting ? 'Creating...' : 'Create Workshop' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue';
import workshopService from '../api/workshopService.js';

const emit = defineEmits(['backToList', 'workshopCreated']);

// Form state
const form = reactive({
  title: '',
  description: '',
  date: '',
  time: '',
  duration: null,
  location: '',
  capacity: null,
  instructor: '',
  delivery_mode: ''
});

// UI state
const submitting = ref(false);
const successMessage = ref('');
const errorMessage = ref('');
const errors = reactive({});

// Methods
const clearError = (field) => {
  if (errors[field]) {
    delete errors[field];
  }
  errorMessage.value = '';
};

const validateForm = () => {
  // Clear previous errors
  Object.keys(errors).forEach(key => delete errors[key]);
  
  let isValid = true;

  // Title validation
  if (!form.title || form.title.trim().length === 0) {
    errors.title = 'Title is required';
    isValid = false;
  } else if (form.title.trim().length < 3) {
    errors.title = 'Title must be at least 3 characters';
    isValid = false;
  }

  // Date validation
  if (!form.date) {
    errors.date = 'Date is required';
    isValid = false;
  } else {
    const selectedDate = new Date(form.date);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    if (selectedDate < today) {
      errors.date = 'Date cannot be in the past';
      isValid = false;
    }
  }

  // Time validation
  if (!form.time) {
    errors.time = 'Time is required';
    isValid = false;
  }

  // Duration validation
  if (!form.duration || form.duration <= 0) {
    errors.duration = 'Duration must be greater than 0';
    isValid = false;
  }

  // Capacity validation
  if (!form.capacity || form.capacity <= 0) {
    errors.capacity = 'Capacity must be greater than 0';
    isValid = false;
  }

  // Delivery mode validation
  if (!form.delivery_mode) {
    errors.delivery_mode = 'Delivery mode is required';
    isValid = false;
  }

  return isValid;
};

const handleSubmit = async () => {
  // Clear previous messages
  successMessage.value = '';
  errorMessage.value = '';

  // Validate form
  if (!validateForm()) {
    errorMessage.value = 'Please fix the errors in the form';
    return;
  }

  submitting.value = true;

  try {
    // Prepare data for API (only include non-empty optional fields)
    const workshopData = {
      title: form.title.trim(),
      date: form.date,
      time: form.time,
      duration: form.duration,
      capacity: form.capacity,
      delivery_mode: form.delivery_mode
    };

    // Add optional fields if provided
    if (form.description && form.description.trim()) {
      workshopData.description = form.description.trim();
    }
    if (form.location && form.location.trim()) {
      workshopData.location = form.location.trim();
    }
    if (form.instructor && form.instructor.trim()) {
      workshopData.instructor = form.instructor.trim();
    }

    // Call API
    const createdWorkshop = await workshopService.createWorkshop(workshopData);
    
    // Show success message
    successMessage.value = `Workshop "${createdWorkshop.title}" has been created successfully!`;
    
    // Emit event
    emit('workshopCreated', createdWorkshop);
    
    // Redirect to list after 2 seconds
    setTimeout(() => {
      emit('backToList');
    }, 2000);
    
  } catch (err) {
    errorMessage.value = err.message || 'Failed to create workshop. Please try again.';
    window.scrollTo({ top: 0, behavior: 'smooth' });
  } finally {
    submitting.value = false;
  }
};

const handleCancel = () => {
  emit('backToList');
};
</script>

<style scoped>
.create-workshop-container {
  animation: fadeIn 0.5s ease-out;
}

/* Page Header */
.page-header {
  margin-bottom: 2rem;
}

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
  margin-bottom: 1.5rem;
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

.header-content {
  text-align: center;
  padding: 1rem 0;
}

.page-title {
  font-size: 2rem;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 0.5rem;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
}

.page-title i {
  color: var(--primary-color);
  font-size: 2rem;
}

.page-subtitle {
  font-size: 1.125rem;
  color: var(--text-secondary);
  margin: 0;
}

/* Form Card */
.form-card {
  background: white;
  border-radius: 1rem;
  padding: 2.5rem;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  border: 1px solid var(--border-color);
  animation: slideUp 0.6s ease-out;
}

/* Workshop Form */
.workshop-form {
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
  font-size: 1.125rem;
}

.form-label.required::after {
  content: '*';
  color: var(--danger-color);
  margin-left: 0.25rem;
}

.form-input {
  padding: 0.875rem 1rem;
  border: 2px solid var(--border-color);
  border-radius: 0.5rem;
  font-size: 1rem;
  transition: all 0.3s ease;
  background: white;
  font-family: inherit;
}

.form-input:focus {
  border-color: var(--primary-color);
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
  outline: none;
}

.form-input:disabled {
  background: var(--bg-secondary);
  cursor: not-allowed;
  opacity: 0.6;
}

.form-input.input-error {
  border-color: var(--danger-color);
}

.form-input.input-error:focus {
  box-shadow: 0 0 0 3px rgba(245, 87, 108, 0.1);
}

.form-textarea {
  resize: vertical;
  min-height: 100px;
  line-height: 1.6;
}

.form-select {
  cursor: pointer;
  appearance: none;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' fill='%23667eea' viewBox='0 0 16 16'%3E%3Cpath d='M7.247 11.14 2.451 5.658C1.885 5.013 2.345 4 3.204 4h9.592a1 1 0 0 1 .753 1.659l-4.796 5.48a1 1 0 0 1-1.506 0z'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 1rem center;
  background-size: 1rem;
  padding-right: 3rem;
}

.error-message {
  color: var(--danger-color);
  font-size: 0.875rem;
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 0.25rem;
}

.error-message::before {
  content: '⚠';
}

/* Form Row */
.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.5rem;
}

/* Form Actions */
.form-actions {
  display: flex;
  gap: 1rem;
  margin-top: 1rem;
  padding-top: 1.5rem;
  border-top: 2px solid var(--border-color);
}

.btn-cancel {
  flex: 1;
}

.btn-submit {
  flex: 2;
  padding: 1rem 2rem;
  font-size: 1.125rem;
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

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

/* Alert Styles */
.alert-content {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
}

.alert-content i {
  font-size: 1.5rem;
  flex-shrink: 0;
}

.alert-content p {
  margin: 0.25rem 0 0;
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
  .form-card {
    padding: 1.5rem;
  }

  .page-title {
    font-size: 1.75rem;
  }

  .page-title i {
    font-size: 1.75rem;
  }

  .form-row {
    grid-template-columns: 1fr;
    gap: 1.5rem;
  }

  .form-actions {
    flex-direction: column-reverse;
  }

  .btn-cancel,
  .btn-submit {
    width: 100%;
  }
}

@media (max-width: 480px) {
  .form-card {
    padding: 1rem;
  }

  .page-title {
    font-size: 1.5rem;
    flex-direction: column;
    gap: 0.5rem;
  }

  .btn-back {
    width: 100%;
    justify-content: center;
  }
}
</style>
