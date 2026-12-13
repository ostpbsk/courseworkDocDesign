<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api.js'
import { dateTime, money, movementNames, number } from '../utils.js'
import '../styles/dashboard.css'

const data = ref(null)
const error = ref('')
const busy = ref(true)
async function load() {
  busy.value = true; error.value = ''
  try { data.value = await api('/dashboard') }
  catch (e) { error.value = e.message }
  finally { busy.value = false }
}
onMounted(load)
</script>

<template>
  <section class="dashboard-page"><div class="page-heading"><div><h1>Огляд складу</h1><p>Поточний стан запасів та останні операції.</p></div><RouterLink to="/movements" class="btn primary">+ Нова операція</RouterLink></div><div v-if="error" class="alert" role="alert">{{ error }} <button class="btn compact secondary" @click="load">Повторити</button></div><div v-if="busy" class="loading">Завантаження…</div><template v-else-if="data"><div class="stat-grid"><div class="stat-card"><span>Активні товари</span><strong>{{ number(data.products) }}</strong><small>Товарних позицій</small></div><div class="stat-card"><span>Залишок на складі</span><strong>{{ number(data.units) }}</strong><small>Одиниць товару</small></div><div class="stat-card"><span>Вартість запасів</span><strong>{{ money(data.value) }}</strong><small>За обліковою ціною</small></div><div class="stat-card warn"><span>Мінімальний запас</span><strong>{{ number(data.low_stock) }}</strong><small>Позицій потребують уваги</small></div></div><div class="dashboard-columns"><div class="panel"><div class="panel-header"><h2>Останні операції</h2><RouterLink to="/movements" class="small">Усі операції</RouterLink></div><div v-if="!data.movements.length" class="empty">Операцій ще немає.</div><div v-else class="table-wrap"><table class="data-table"><thead><tr><th>Товар</th><th>Операція</th><th class="numeric">Зміна</th><th>Дата, UTC</th></tr></thead><tbody><tr v-for="item in data.movements" :key="item.id"><td><strong>{{ item.product_name }}</strong><div class="muted small">{{ item.product_sku }}</div></td><td><span :class="['pill',item.kind]">{{ movementNames[item.kind] }}</span></td><td class="numeric" :class="item.delta > 0 ? 'number-positive' : 'number-negative'">{{ item.delta > 0 ? '+' : '' }}{{ number(item.delta) }}</td><td class="muted">{{ dateTime(item.created_at) }}</td></tr></tbody></table></div></div><div class="panel dashboard-alerts"><div class="panel-header"><h2>Потребують уваги</h2><span class="pill warning">{{ data.unread }} нових</span></div><div v-if="!data.notifications.length" class="empty">Усі запаси вище встановленого мінімуму.</div><div v-for="item in data.notifications" :key="item.id" class="dashboard-notice"><span class="notice-mark">!</span><div><strong>{{ item.message }}</strong><small>{{ dateTime(item.created_at) }} UTC</small></div></div><RouterLink to="/notifications" class="btn secondary dashboard-notifications-link">Усі сповіщення</RouterLink></div></div></template></section>
</template>
