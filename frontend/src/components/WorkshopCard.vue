<template>
  <div class="workshop-card" @click="$emit('viewDetails', workshop.id)">
    <div class="card-header">
      <h3 class="card-title">{{ workshop.title }}</h3>
      <span class="badge" :class="statusBadgeClass">
        <i :class="statusIcon"></i>
        {{ workshop.status }}
      </span>
    </div>
    
    <p v-if="workshop.description" class="card-description">
      {{ truncateText(workshop.description, 120) }}
    </p>
    
    <div class="card-details">
      <div class="detail-row">
        <div class="detail-item">
          <i class="bi bi-calendar3"></i>
          <span>{{ formatDate(workshop.date) }}</span>
        </div>
        <div class="detail-item">
          <i class="bi bi-clock"></i>
          <span>{{ workshop.time }}</span>
        </div>
      </div>
      
      <div class="detail-row" v-if="workshop.location || workshop.instructor">
        <div class="detail-item" v-if="workshop.location">
          <i class="bi bi-geo-alt"></i>
          <span>{{ workshop.location }}</span>
        </div>
        <div class="detail-item" v-if="workshop.instructor">
          <i class="bi bi-person-badge"></i>
          <span>{{ workshop.instructor }}</span>
        </div>
      </div>
      
      <div class="detail-row capacity-row">
        <div class="detail-item">
          <i class="bi bi-people"></i>
          <span>Capacity: <strong>{{ workshop.capacity }}</strong></span>
        </div>
        <div class="detail-item spots-item" :class="spotsClass">
          <i :class="spotsIcon"></i>
          <span>
            <strong>{{ availableSpots === 0 ? 'Full' : `${availableSpots} spots` }}</strong>
          </span>
        </div>
      </div>
    </div>
    
    <div class="card-footer">
      <button 
        v-if="showRegisterButton"
        class="btn btn-primary btn-register"
        :disabled="availableSpots === 0"
        @click.stop="$emit('register', workshop.id)"
      >
        <i class="bi bi-pencil-square"></i>
        {{ availableSpots === 0 ? 'Workshop Full' : 'Register Now' }}
      </button>
      <button class="btn btn-outline btn-details">
        <i class="bi bi-info-circle"></i>
        View Details
      </button>
    </div>

    <div class="card-overlay">
      <i class="bi bi-arrow-right-circle"></i>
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

// Calculate available spots
const availableSpots = computed(() => {
  const capacity = props.workshop.capacity || 0;
  const registered = props.workshop.registered_count || 0;
  return Math.max(0, capacity - registered);
});

// Determine status badge class
const statusBadgeClass = computed(() => {
  const status = props.workshop.status;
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

// Status icon
const statusIcon = computed(() => {
  const status = props.workshop.status;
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

// Spots styling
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

// Show register button
const showRegisterButton = computed(() => {
  const status = props.workshop.status;
  const signupsEnabled = props.workshop.signups_enabled;
  return status === 'pending' && signupsEnabled === true;
});

// Helper functions
const truncateText = (text, maxLength) => {
  if (!text) return '';
  if (text.length <= maxLength) return text;
  return text.substring(0, maxLength) + '...';
};

const formatDate = (dateString) => {
  if (!dateString) return '';
  try {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
      weekday: 'short', 
      year: 'numeric', 
      month: 'short', 
      day: 'numeric' 
    });
  } catch {
    return dateString;
  }
};
</script>

<style scoped>
.workshop-card {
  position: relative;
  background: white;
  border-radius: 1rem;
  padding: 1.5rem;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: 2px solid transparent;
  overflow: hidden;
}

.workshop-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  transform: scaleX(0);
  transform-origin: left;
  transition: transform 0.3s ease;
}

.workshop-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
  border-color: #667eea;
}

.workshop-card:hover::before {
  transform: scaleX(1);
}

.workshop-card:hover .card-overlay {
  opacity: 1;
  transform: translate(-50%, -50%) scale(1);
}

.card-overlay {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%) scale(0.8);
  opacity: 0;
  font-size: 4rem;
  color: rgba(102, 126, 234, 0.1);
  pointer-events: none;
  transition: all 0.3s ease;
  z-index: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
  margin-bottom: 1rem;
  position: relative;
  z-index: 1;
}

.card-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
  flex: 1;
  line-height: 1.3;
}

.badge {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  flex-shrink: 0;
  animation: fadeIn 0.5s ease-out;
}

.badge i {
  font-size: 0.875rem;
}

.card-description {
  color: var(--text-secondary);
  font-size: 0.9375rem;
  line-height: 1.6;
  margin-bottom: 1.5rem;
  position: relative;
  z-index: 1;
}

.card-details {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin-bottom: 1.5rem;
  position: relative;
  z-index: 1;
}

.detail-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 0.75rem;
}

.detail-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.9375rem;
  color: var(--text-secondary);
}

.detail-item i {
  color: var(--primary-color);
  font-size: 1rem;
  flex-shrink: 0;
}

.detail-item strong {
  color: var(--text-primary);
}

.capacity-row {
  padding-top: 0.75rem;
  border-top: 1px solid var(--border-color);
}

.spots-item {
  font-weight: 600;
}

.spots-available {
  color: #28a745;
}

.spots-available i {
  color: #28a745;
}

.spots-low {
  color: #feca57;
}

.spots-low i {
  color: #feca57;
}

.spots-full {
  color: #dc3545;
}

.spots-full i {
  color: #dc3545;
}

.card-footer {
  display: flex;
  gap: 0.75rem;
  position: relative;
  z-index: 1;
}

.btn {
  flex: 1;
  font-size: 0.9375rem;
  padding: 0.75rem 1rem;
}

.btn i {
  font-size: 1rem;
}

.btn-register {
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(102, 126, 234, 0.4);
  }
  50% {
    box-shadow: 0 0 0 8px rgba(102, 126, 234, 0);
  }
}

.btn-details {
  background: transparent;
  border: 2px solid var(--border-color);
  color: var(--text-primary);
}

.btn-details:hover:not(:disabled) {
  background: var(--bg-secondary);
  border-color: var(--primary-color);
  color: var(--primary-color);
}

/* Responsive Design */
@media (max-width: 768px) {
  .workshop-card {
    padding: 1.25rem;
  }

  .card-title {
    font-size: 1.25rem;
  }

  .detail-row {
    grid-template-columns: 1fr;
  }

  .card-footer {
    flex-direction: column;
  }
}

@media (max-width: 480px) {
  .card-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .badge {
    align-self: flex-start;
  }
}
</style>
