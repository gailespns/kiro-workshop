<script setup>
import { ref } from 'vue';
import WorkshopList from './components/WorkshopList.vue';
import WorkshopDetails from './components/WorkshopDetails.vue';
import CreateWorkshop from './components/CreateWorkshop.vue';

// Navigation state
const currentView = ref('list'); // 'list', 'details', or 'create'
const selectedWorkshopId = ref(null);

// Handle navigation to workshop details
const handleViewDetails = (workshopId) => {
  selectedWorkshopId.value = workshopId;
  currentView.value = 'details';
  window.scrollTo({ top: 0, behavior: 'smooth' });
};

// Handle navigation back to list
const handleBackToList = () => {
  currentView.value = 'list';
  selectedWorkshopId.value = null;
  window.scrollTo({ top: 0, behavior: 'smooth' });
};

// Handle navigation to create workshop
const handleCreateWorkshop = () => {
  currentView.value = 'create';
  window.scrollTo({ top: 0, behavior: 'smooth' });
};

// Handle workshop created
const handleWorkshopCreated = () => {
  // Optionally refresh the list or show a message
  // For now, the CreateWorkshop component will handle the redirect
};
</script>

<template>
  <div class="app-wrapper">
    <!-- Header -->
    <header class="app-header">
      <div class="header-content">
        <div class="header-brand">
          <i class="bi bi-calendar-event"></i>
          <h1 class="header-title">Workshop Management</h1>
        </div>
        <nav class="header-nav">
          <button 
            class="nav-link" 
            :class="{ active: currentView === 'list' }"
            @click="handleBackToList"
          >
            <i class="bi bi-list-ul"></i>
            <span>Workshops</span>
          </button>
          <button 
            class="nav-link nav-link-create" 
            :class="{ active: currentView === 'create' }"
            @click="handleCreateWorkshop"
          >
            <i class="bi bi-plus-circle"></i>
            <span>Create Workshop</span>
          </button>
        </nav>
      </div>
    </header>

    <!-- Main Content -->
    <main class="app-main">
      <div class="container">
        <!-- Workshop List View -->
        <transition name="fade" mode="out-in">
          <WorkshopList 
            v-if="currentView === 'list'"
            @viewDetails="handleViewDetails"
            key="list"
          />
          
          <!-- Workshop Details View -->
          <WorkshopDetails 
            v-else-if="currentView === 'details' && selectedWorkshopId"
            :workshopId="selectedWorkshopId"
            @backToList="handleBackToList"
            key="details"
          />
          
          <!-- Create Workshop View -->
          <CreateWorkshop 
            v-else-if="currentView === 'create'"
            @backToList="handleBackToList"
            @workshopCreated="handleWorkshopCreated"
            key="create"
          />
        </transition>
      </div>
    </main>

    <!-- Footer -->
    <footer class="app-footer">
      <div class="footer-content">
        <p class="footer-text">
          <i class="bi bi-code-slash"></i>
          Workshop Management System &copy; {{ new Date().getFullYear() }}
        </p>
        <div class="footer-links">
          <a href="#" class="footer-link">
            <i class="bi bi-info-circle"></i> About
          </a>
          <a href="#" class="footer-link">
            <i class="bi bi-question-circle"></i> Help
          </a>
          <a href="#" class="footer-link">
            <i class="bi bi-envelope"></i> Contact
          </a>
        </div>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.app-wrapper {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}

/* Header Styles */
.app-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
  position: sticky;
  top: 0;
  z-index: 1000;
  animation: slideDown 0.5s ease-out;
}

@keyframes slideDown {
  from {
    transform: translateY(-100%);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.header-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 1.25rem 1.5rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 2rem;
}

.header-brand {
  display: flex;
  align-items: center;
  gap: 1rem;
  color: white;
}

.header-brand i {
  font-size: 2rem;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.1);
  }
}

.header-title {
  font-size: 1.75rem;
  font-weight: 700;
  margin: 0;
  color: white;
  text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
}

.header-nav {
  display: flex;
  gap: 1rem;
}

.nav-link {
  background: rgba(255, 255, 255, 0.1);
  color: white;
  border: 2px solid rgba(255, 255, 255, 0.2);
  padding: 0.625rem 1.25rem;
  border-radius: 0.5rem;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  transition: all 0.3s ease;
  backdrop-filter: blur(10px);
}

.nav-link:hover {
  background: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.4);
  transform: translateY(-2px);
}

.nav-link.active {
  background: white;
  color: #667eea;
  border-color: white;
}

.nav-link-create {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  border-color: rgba(255, 255, 255, 0.3);
}

.nav-link-create:hover {
  background: linear-gradient(135deg, #00f2fe 0%, #4facfe 100%);
  border-color: rgba(255, 255, 255, 0.5);
}

.nav-link-create.active {
  background: white;
  color: #4facfe;
  border-color: white;
}

.nav-link i {
  font-size: 1.125rem;
}

/* Main Content */
.app-main {
  flex: 1;
  padding: 2rem 0;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 1.5rem;
}

/* Footer Styles */
.app-footer {
  background: linear-gradient(135deg, #434343 0%, #000000 100%);
  color: white;
  padding: 2rem 0;
  margin-top: auto;
  box-shadow: 0 -4px 6px -1px rgba(0, 0, 0, 0.1);
}

.footer-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 1.5rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 2rem;
}

.footer-text {
  margin: 0;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.9375rem;
  color: rgba(255, 255, 255, 0.8);
}

.footer-links {
  display: flex;
  gap: 1.5rem;
}

.footer-link {
  color: rgba(255, 255, 255, 0.8);
  text-decoration: none;
  display: flex;
  align-items: center;
  gap: 0.375rem;
  font-size: 0.9375rem;
  transition: color 0.3s ease;
}

.footer-link:hover {
  color: white;
}

/* Transitions */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.fade-enter-from {
  opacity: 0;
  transform: translateY(20px);
}

.fade-leave-to {
  opacity: 0;
  transform: translateY(-20px);
}

/* Responsive Design */
@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    gap: 1rem;
    padding: 1rem;
  }

  .header-title {
    font-size: 1.5rem;
  }

  .header-brand i {
    font-size: 1.5rem;
  }

  .footer-content {
    flex-direction: column;
    text-align: center;
    gap: 1rem;
  }

  .footer-links {
    flex-wrap: wrap;
    justify-content: center;
  }

  .app-main {
    padding: 1rem 0;
  }
}

@media (max-width: 480px) {
  .header-brand {
    gap: 0.5rem;
  }

  .header-title {
    font-size: 1.25rem;
  }

  .nav-link span {
    display: none;
  }

  .nav-link {
    padding: 0.5rem 0.75rem;
  }
}
</style>
