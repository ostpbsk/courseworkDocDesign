<script setup>
import { computed, onMounted, ref } from 'vue'
import { api, session } from '../api.js'
import { money, number } from '../utils.js'
import '../styles/products.css'

const products = ref([]), partners = ref([]), error = ref(''), formError = ref(''), success = ref(''), busy = ref(true), saving = ref(false), search = ref(''), filter = ref('active'), editing = ref(null)
const isAdmin = computed(() => session.user?.role === 'admin')
const suppliers = computed(() => partners.value.filter(p => ['supplier','both'].includes(p.kind) && (p.active || p.id === editing.value?.supplier_id)))
const filtered = computed(() => products.value.filter(p => `${p.name} ${p.sku} ${p.supplier_name}`.toLowerCase().includes(search.value.toLowerCase()) && (filter.value === 'all' || (filter.value === 'active' && p.active) || (filter.value === 'low' && p.low_stock) || (filter.value === 'archived' && !p.active))))
function create() { editing.value = { name: '', sku: '', supplier_id: '', quantity: 0, min_stock: 5, price: '', active: true }; formError.value = ''; success.value = '' }
function edit(p) { editing.value = { ...p }; formError.value = ''; success.value = '' }
async function load() {
  busy.value = true; error.value = ''
  try { [products.value, partners.value] = await Promise.all([api('/products'), api('/partners')]) }
  catch (e) { error.value = e.message }
  finally { busy.value = false }
}
async function save() {
  saving.value = true; formError.value = ''
  const item = editing.value
  const body = { sku: item.sku, name: item.name, supplier_id: item.supplier_id, min_stock: item.min_stock, price: item.price, active: item.active }
  if (!item.id) body.quantity = item.quantity
  try { await api(item.id ? `/products/${item.id}` : '/products', { method: item.id ? 'PUT' : 'POST', body }); editing.value = null; success.value = 'Товар збережено.'; await load() }
  catch (e) { formError.value = e.message }
  finally { saving.value = false }
}
onMounted(load)
</script>

<template>
  <section class="products-page"><div class="page-heading"><div><h1>Товари</h1><p>Номенклатура, облікова ціна, постачальники та поточні залишки.</p></div><button v-if="isAdmin" class="btn primary" @click="create">+ Додати товар</button></div><div v-if="error" class="alert" role="alert">{{ error }} <button class="btn secondary compact" @click="load">Повторити</button></div><div v-if="success" class="alert success">{{ success }}</div><form v-if="editing" class="panel product-form" @submit.prevent="save"><div class="panel-header"><h2>{{ editing.id ? 'Редагування товару' : 'Новий товар' }}</h2><button type="button" class="btn secondary compact" @click="editing = null">Закрити</button></div><div v-if="formError" class="alert" role="alert">{{ formError }}</div><div v-if="!suppliers.length" class="alert info">Спочатку додайте постачальника в розділі <RouterLink to="/partners">Контрагенти</RouterLink>.</div><div class="form-grid"><label class="field"><span>Назва</span><input v-model="editing.name" required maxlength="180" /></label><label class="field"><span>Артикул</span><input v-model="editing.sku" required maxlength="80" /></label><label class="field"><span>Постачальник</span><select v-model="editing.supplier_id" required><option disabled value="">Оберіть постачальника</option><option v-for="p in suppliers" :key="p.id" :value="p.id">{{ p.name }}{{ p.active ? '' : ' (неактивний)' }}</option></select></label><label class="field"><span>Облікова ціна, грн</span><input v-model="editing.price" type="number" min="0" max="999999999999.99" step="0.01" required /></label><label v-if="!editing.id" class="field"><span>Початковий залишок, шт.</span><input v-model.number="editing.quantity" type="number" min="0" step="1" required /></label><label class="field"><span>Мінімальний запас, шт.</span><input v-model.number="editing.min_stock" type="number" min="0" step="1" required /></label><label v-if="editing.id" class="check-field full"><input v-model="editing.active" type="checkbox" /> Активний товар (архівувати можна лише за нульового залишку)</label></div><p v-if="editing.id" class="muted small product-hint">Зміна кількості здійснюється через розділ «Рух товарів». Зміни ціни зберігаються в історії.</p><div class="form-actions"><button type="button" class="btn secondary" @click="editing = null">Скасувати</button><button class="btn primary" :disabled="saving || !suppliers.length">{{ saving ? 'Збереження…' : 'Зберегти товар' }}</button></div></form><div class="panel"><div class="toolbar"><label class="field grow"><span>Пошук</span><input v-model="search" placeholder="Назва, артикул або постачальник" /></label><label class="field"><span>Статус</span><select v-model="filter"><option value="active">Активні</option><option value="all">Усі товари</option><option value="low">Мінімальний запас</option><option value="archived">Архівні</option></select></label></div><div v-if="busy" class="loading">Завантаження…</div><div v-else-if="!filtered.length" class="empty">Товарів не знайдено.</div><div v-else class="table-wrap"><table class="data-table"><thead><tr><th>Товар / Артикул</th><th>Постачальник</th><th class="numeric">Ціна</th><th class="numeric">Залишок</th><th class="numeric">Мінімум</th><th>Статус</th><th v-if="isAdmin">Дії</th></tr></thead><tbody><tr v-for="p in filtered" :key="p.id"><td><strong>{{ p.name }}</strong><div class="sku">{{ p.sku }}</div></td><td>{{ p.supplier_name }}</td><td class="numeric">{{ money(p.price) }}</td><td class="numeric"><strong>{{ number(p.quantity) }}</strong></td><td class="numeric muted">{{ number(p.min_stock) }}</td><td><span :class="['pill', !p.active ? 'neutral' : p.low_stock ? 'warning' : 'good']">{{ !p.active ? 'Архівний' : p.low_stock ? 'Низький запас' : 'У наявності' }}</span></td><td v-if="isAdmin"><button class="btn secondary compact" @click="edit(p)">Редагувати</button></td></tr></tbody></table></div></div></section>
</template>
