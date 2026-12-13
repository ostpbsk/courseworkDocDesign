<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { api } from '../api.js'
import { dateTime, movementNames, number, query } from '../utils.js'
import '../styles/movements.css'

const products = ref([]), partners = ref([]), movements = ref([]), error = ref(''), formError = ref(''), success = ref(''), busy = ref(true), saving = ref(false)
const showForm = ref(true)
const blank = () => ({ kind: 'receipt', product_id: '', quantity: 1, partner_id: '', note: '' })
const form = ref(blank())
const filters = ref({ kind: '', product_id: '', from: '', to: '' })
const selected = computed(() => products.value.find(p => p.id === form.value.product_id))
const availablePartners = computed(() => partners.value.filter(p => p.active && (p.kind === 'both' || p.kind === (form.value.kind === 'receipt' ? 'supplier' : 'customer'))))
const projected = computed(() => selected.value ? selected.value.quantity + (form.value.kind === 'receipt' ? 1 : -1) * Number(form.value.quantity || 0) : null)
function defaultPartner() { form.value.partner_id = form.value.kind === 'receipt' && selected.value && availablePartners.value.some(p => p.id === selected.value.supplier_id) ? selected.value.supplier_id : '' }
watch([() => form.value.kind, () => form.value.product_id], defaultPartner)
async function load() {
  busy.value = true; error.value = ''
  try { [products.value, partners.value, movements.value] = await Promise.all([api('/products'), api('/partners'), api(`/movements?${query(filters.value)}`)]) }
  catch (e) { error.value = e.message }
  finally { busy.value = false }
}
async function save() {
  saving.value = true; formError.value = ''; success.value = ''
  try {
    const result = await api('/movements', { method: 'POST', body: { ...form.value, partner_id: form.value.kind === 'write_off' ? null : form.value.partner_id } })
    success.value = `Операцію проведено. Документ: ${result.document_number}.`
    form.value = blank(); await load()
  } catch (e) { formError.value = e.message }
  finally { saving.value = false }
}
function resetFilters() { filters.value = { kind: '', product_id: '', from: '', to: '' }; load() }
onMounted(load)
</script>

<template>
  <section class="movements-page"><div class="page-heading"><div><h1>Рух товарів</h1><p>Надходження, відвантаження та списання з автоматичним формуванням документів.</p></div><button class="btn primary" @click="showForm = !showForm">{{ showForm ? 'Згорнути форму' : '+ Нова операція' }}</button></div><div v-if="error" class="alert" role="alert">{{ error }}</div><div v-if="success" class="alert success">{{ success }}</div><form v-if="showForm" class="panel movement-form" @submit.prevent="save"><h2>Нова складська операція</h2><div v-if="formError" class="alert" role="alert">{{ formError }}</div><div class="movement-types"><button v-for="(name,kind) in movementNames" :key="kind" type="button" :class="['movement-type', { selected: form.kind === kind }]" @click="form.kind = kind"><span :class="['pill',kind]">{{ kind === 'receipt' ? '+' : '−' }}</span>{{ name }}</button></div><div class="form-grid"><label class="field"><span>Товар</span><select v-model="form.product_id" required><option value="" disabled>Оберіть товар</option><option v-for="p in products.filter(p => p.active)" :key="p.id" :value="p.id">{{ p.name }} · {{ p.sku }}</option></select></label><label class="field"><span>Кількість, шт.</span><input v-model.number="form.quantity" type="number" min="1" step="1" required /></label><label v-if="form.kind !== 'write_off'" class="field full"><span>{{ form.kind === 'receipt' ? 'Постачальник' : 'Покупець / контрагент' }}</span><select v-model="form.partner_id" required><option value="" disabled>Оберіть контрагента</option><option v-for="p in availablePartners" :key="p.id" :value="p.id">{{ p.name }}</option></select></label><label class="field full"><span>{{ form.kind === 'write_off' ? 'Причина списання' : 'Примітка (необов’язково)' }}</span><textarea v-model="form.note" maxlength="1000" :required="form.kind === 'write_off'" /></label></div><div v-if="selected" class="movement-balance"><span>Поточний залишок <strong>{{ number(selected.quantity) }} шт.</strong></span><span class="balance-arrow">→</span><span>Після операції <strong :class="{ 'number-negative': projected < 0 }">{{ number(projected) }} шт.</strong></span></div><div class="form-actions"><button class="btn primary" :disabled="saving || (projected !== null && projected < 0)">{{ saving ? 'Проведення…' : 'Провести операцію' }}</button></div></form><div class="panel"><div class="panel-header"><h2>Журнал операцій</h2></div><form class="toolbar movement-filters" @submit.prevent="load"><label class="field"><span>Тип</span><select v-model="filters.kind"><option value="">Усі типи</option><option v-for="(name,kind) in movementNames" :key="kind" :value="kind">{{ name }}</option></select></label><label class="field grow"><span>Товар</span><select v-model="filters.product_id"><option value="">Усі товари</option><option v-for="p in products" :key="p.id" :value="p.id">{{ p.sku }} — {{ p.name }}</option></select></label><label class="field"><span>Від (UTC)</span><input v-model="filters.from" type="date" /></label><label class="field"><span>До (UTC)</span><input v-model="filters.to" type="date" :min="filters.from" /></label><button class="btn primary">Застосувати</button><button type="button" class="btn secondary" @click="resetFilters">Скинути</button></form><div v-if="busy" class="loading">Завантаження…</div><div v-else-if="!movements.length" class="empty">Операцій не знайдено.</div><div v-else class="table-wrap"><table class="data-table"><thead><tr><th>Дата, UTC</th><th>Тип</th><th>Товар</th><th class="numeric">Зміна</th><th class="numeric">Залишок</th><th>Контрагент</th><th>Документ</th><th>Примітка</th></tr></thead><tbody><tr v-for="m in movements" :key="m.id"><td>{{ dateTime(m.created_at) }}</td><td><span :class="['pill',m.kind]">{{ movementNames[m.kind] }}</span></td><td><strong>{{ m.product_name }}</strong><div class="muted small">{{ m.product_sku }}</div></td><td class="numeric" :class="m.delta > 0 ? 'number-positive' : 'number-negative'">{{ m.delta > 0 ? '+' : '' }}{{ number(m.delta) }}</td><td class="numeric">{{ number(m.balance_after) }}</td><td>{{ m.partner_name || '—' }}</td><td><RouterLink :to="`/documents/${m.document_id}`">{{ m.document_number }}</RouterLink></td><td class="wrap muted">{{ m.note || '—' }}</td></tr></tbody></table></div></div></section>
</template>
