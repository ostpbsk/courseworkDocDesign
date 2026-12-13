<script setup>
import { computed, onMounted, ref } from 'vue'
import { api } from '../api.js'
import { dateTime } from '../utils.js'
import '../styles/notifications.css'

const items = ref([]), error = ref(''), busy = ref(true), saving = ref(null), filter = ref('active')
const active = computed(() => items.value.filter(n => !n.resolved_at))
const unread = computed(() => active.value.filter(n => !n.read_at).length)
const filtered = computed(() => items.value.filter(n => filter.value === 'all' || (filter.value === 'active' && !n.resolved_at) || (filter.value === 'unread' && !n.read_at && !n.resolved_at) || (filter.value === 'resolved' && n.resolved_at)))
async function load() { busy.value = true; error.value = ''; try { items.value = await api('/notifications') } catch (e) { error.value = e.message } finally { busy.value = false } }
async function markRead(item) { saving.value = item.id; error.value = ''; try { const updated = await api(`/notifications/${item.id}/read`, { method:'PATCH' }); items.value = items.value.map(n => n.id === updated.id ? updated : n) } catch (e) { error.value = e.message } finally { saving.value = null } }
onMounted(load)
</script>

<template>
  <section class="notifications-page"><div class="page-heading"><div><h1>Сповіщення</h1><p>Автоматичні попередження про досягнення мінімального запасу.</p></div><button class="btn secondary" :disabled="busy" @click="load">Оновити</button></div><div class="notification-summary"><div class="stat-card warn"><span>Активні попередження</span><strong>{{ active.length }}</strong></div><div class="stat-card"><span>Непрочитані</span><strong>{{ unread }}</strong></div><div class="stat-card"><span>Вирішені</span><strong>{{ items.length - active.length }}</strong></div></div><div v-if="error" class="alert" role="alert">{{ error }}</div><div class="panel"><div class="panel-header"><h2>Журнал сповіщень</h2><select v-model="filter" class="search-input notice-filter"><option value="active">Активні</option><option value="unread">Непрочитані</option><option value="resolved">Вирішені</option><option value="all">Усі</option></select></div><div v-if="busy" class="loading">Завантаження…</div><div v-else-if="!filtered.length" class="empty">Сповіщень немає.</div><div v-else class="notification-list"><article v-for="n in filtered" :key="n.id" :class="['notification-item',{'notification-unread': !n.read_at && !n.resolved_at}]"><div :class="['notification-icon',n.resolved_at ? 'resolved-icon' : '']">{{ n.resolved_at ? '✓' : '!' }}</div><div class="notification-copy"><div class="notification-status"><span :class="['pill',n.resolved_at ? 'good' : 'warning']">{{ n.resolved_at ? 'Вирішено' : 'Низький запас' }}</span><span v-if="!n.read_at && !n.resolved_at" class="unread-dot"></span></div><p>{{ n.message }}</p><small>Створено: {{ dateTime(n.created_at) }} UTC<span v-if="n.resolved_at"> · Вирішено: {{ dateTime(n.resolved_at) }} UTC</span></small></div><button v-if="!n.read_at && !n.resolved_at" class="btn secondary compact" :disabled="saving !== null" @click="markRead(n)">Позначити прочитаним</button></article></div></div></section>
</template>
