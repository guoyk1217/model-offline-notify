<script setup>
import { ref, onMounted } from 'vue'

const models = ref([])
const isTriggering = ref(false)
const notification = ref(null)

const fetchModels = async () => {
  try {
    const response = await fetch('/api/dashboard/models')
    const result = await response.json()
    if (result.status === 'ok') {
      models.value = result.data
    }
  } catch (err) {
    console.error("Failed to fetch models", err)
  }
}

const triggerScrape = async () => {
  isTriggering.value = true
  notification.value = null
  try {
    const response = await fetch('/api/trigger/run', { method: 'POST' })
    const result = await response.json()
    if (result.status === 'ok') {
      let totalNew = 0
      result.details.forEach(d => totalNew += d.new_models || 0)
      notification.value = { type: 'success', text: `抓取完成！共发现 ${totalNew} 个新下线模型。` }
      fetchModels()
    } else {
      notification.value = { type: 'error', text: '抓取失败，请查看控制台。' }
    }
  } catch (err) {
    notification.value = { type: 'error', text: '网络请求失败' }
  } finally {
    isTriggering.value = false
    setTimeout(() => { notification.value = null }, 5000)
  }
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString()
}

onMounted(() => {
  fetchModels()
})
</script>

<template>
  <div class="app-container">
    <div class="background-orbs">
      <div class="orb orb-1"></div>
      <div class="orb orb-2"></div>
      <div class="orb orb-3"></div>
    </div>
    
    <main class="glass-panel main-content">
      <header class="header">
        <div>
          <h1 class="title">大模型下线监控通知平台</h1>
          <p class="subtitle">实时追踪百炼、豆包等平台模型退役状态</p>
        </div>
        <button 
          class="btn-primary" 
          @click="triggerScrape" 
          :disabled="isTriggering"
        >
          <span v-if="!isTriggering">
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.59-9.21l5.94-4.15"/></svg>
            立即扫描
          </span>
          <span v-else class="loading-text">
            扫描中...
          </span>
        </button>
      </header>

      <Transition name="fade">
        <div v-if="notification" :class="['notification', notification.type]">
          {{ notification.text }}
        </div>
      </Transition>

      <div class="table-container">
        <table class="data-table">
          <thead>
            <tr>
              <th>平台</th>
              <th>模型名称</th>
              <th>预计下线日期</th>
              <th>抓取时间</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in models" :key="item.id">
              <td>
                <span :class="['badge', item.platform_name === '百炼' ? 'badge-bailian' : 'badge-doubao']">
                  {{ item.platform_name }}
                </span>
              </td>
              <td class="font-bold">{{ item.model_name }}</td>
              <td class="text-warning">{{ item.offline_date }}</td>
              <td class="text-muted">{{ formatDate(item.created_at) }}</td>
            </tr>
            <tr v-if="models.length === 0">
              <td colspan="4" class="empty-state">
                暂无模型下线记录
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </main>
  </div>
</template>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
  font-family: 'Inter', system-ui, sans-serif;
  color-scheme: dark;
}

.app-container {
  min-height: 100vh;
  width: 100vw;
  background: #0f172a;
  color: #e2e8f0;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding: 3rem 1rem;
  position: relative;
  overflow-x: hidden;
  box-sizing: border-box;
}

/* Background animated Orbs */
.background-orbs {
  position: absolute;
  top: 0; left: 0; width: 100%; height: 100%;
  overflow: hidden;
  z-index: 0;
  pointer-events: none;
}
.orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  opacity: 0.5;
  animation: float 20s infinite alternate;
}
.orb-1 { width: 400px; height: 400px; background: #4f46e5; top: -100px; left: -100px; }
.orb-2 { width: 300px; height: 300px; background: #ec4899; bottom: -50px; right: -50px; animation-delay: -5s; }
.orb-3 { width: 350px; height: 350px; background: #0ea5e9; top: 40%; left: 60%; animation-delay: -10s; }

@keyframes float {
  0% { transform: translate(0, 0) scale(1); }
  100% { transform: translate(50px, 50px) scale(1.1); }
}

.glass-panel {
  background: rgba(30, 41, 59, 0.7);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 24px;
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
  z-index: 1;
}

.main-content {
  width: 100%;
  max-width: 1200px;
  padding: 2.5rem;
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
  padding-bottom: 1.5rem;
}

.title {
  font-size: 2rem;
  font-weight: 700;
  margin: 0;
  background: linear-gradient(to right, #60a5fa, #a78bfa);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.subtitle {
  color: #94a3b8;
  margin: 0.5rem 0 0 0;
  font-size: 0.95rem;
}

.btn-primary {
  background: linear-gradient(135deg, #4f46e5 0%, #3b82f6 100%);
  color: white;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 12px;
  font-weight: 600;
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.3s ease;
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  box-shadow: 0 4px 14px rgba(59, 130, 246, 0.3);
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(59, 130, 246, 0.4);
}

.btn-primary:disabled {
  opacity: 0.7;
  cursor: not-allowed;
  filter: grayscale(0.5);
}

.notification {
  padding: 1rem 1.5rem;
  border-radius: 12px;
  font-weight: 500;
  display: flex;
  align-items: center;
  animation: slideIn 0.3s ease-out;
}

.notification.success {
  background: rgba(16, 185, 129, 0.1);
  color: #34d399;
  border: 1px solid rgba(52, 211, 153, 0.2);
}

.notification.error {
  background: rgba(239, 68, 68, 0.1);
  color: #f87171;
  border: 1px solid rgba(248, 113, 113, 0.2);
}

@keyframes slideIn {
  from { opacity: 0; transform: translateY(-10px); }
  to { opacity: 1; transform: translateY(0); }
}

.fade-enter-active, .fade-leave-active {
  transition: opacity 0.5s ease;
}
.fade-enter-from, .fade-leave-to {
  opacity: 0;
}

.table-container {
  overflow-x: auto;
  border-radius: 12px;
  background: rgba(15, 23, 42, 0.4);
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
}

.data-table th {
  background: rgba(255, 255, 255, 0.03);
  padding: 1.25rem 1.5rem;
  color: #cbd5e1;
  font-weight: 600;
  font-size: 0.9rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}

.data-table td {
  padding: 1.25rem 1.5rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.03);
  font-size: 0.95rem;
}

.data-table tr:hover td {
  background: rgba(255, 255, 255, 0.02);
}

.data-table tr:last-child td {
  border-bottom: none;
}

.badge {
  padding: 0.35rem 0.75rem;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 600;
  letter-spacing: 0.5px;
}

.badge-bailian {
  background: rgba(249, 115, 22, 0.15);
  color: #fdba74;
  border: 1px solid rgba(249, 115, 22, 0.3);
}

.badge-doubao {
  background: rgba(56, 189, 248, 0.15);
  color: #7dd3fc;
  border: 1px solid rgba(56, 189, 248, 0.3);
}

.font-bold {
  font-weight: 600;
  color: #f8fafc;
}

.text-warning {
  color: #fbbf24;
  font-weight: 500;
}

.text-muted {
  color: #64748b;
  font-size: 0.85rem;
}

.empty-state {
  text-align: center;
  padding: 4rem !important;
  color: #64748b;
  font-style: italic;
}
</style>
