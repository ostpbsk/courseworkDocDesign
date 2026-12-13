<script setup>
import { computed, onMounted, ref } from 'vue'
import { api } from '../api.js'
import { dateTime, money, movementNames } from '../utils.js'
import '../styles/documents.css'

const documents = ref([]), error = ref(''), busy = ref(true), search = ref(''), kind = ref('')
const filtered = computed(() => documents.value.filter(d => `${d.number} ${d.title} ${d.movement.product_name} ${d.movement.partner_name}`.toLowerCase().includes(search.value.toLowerCase()) && (!kind.value || d.movement.kind === kind.value)))
async function load() { busy.value = true; error.value = ''; try { documents.value = await api('/documents') } catch (e) { error.value = e.message } finally { busy.value = false } }
onMounted(load)
</script>

<template>
  <section class="documents-page"><div class="page-heading"><div><h1>Документи</h1><p>Прибуткові та видаткові накладні, акти списання. Документи створюються під час проведення операцій.</p></div></div><div v-if="error" class="alert" role="alert">{{ error }} <button class="btn secondary compact" @click="load">Повторити</button></div><div class="panel"><div class="toolbar"><label class="field grow"><span>Пошук</span><input v-model="search" placeholder="Номер, товар або контрагент" /></label><label class="field"><span>Тип операції</span><select v-model="kind"><option value="">Усі документи</option><option v-for="(name,key) in movementNames" :key="key" :value="key">{{ name }}</option></select></label></div><div v-if="busy" class="loading">Завантаження…</div><div v-else-if="!filtered.length" class="empty">Документів не знайдено.</div><div v-else class="table-wrap"><table class="data-table"><thead><tr><th>Номер</th><th>Вид документа</th><th>Товар</th><th>Контрагент</th><th>Дата, UTC</th><th class="numeric">Сума</th><th>Дії</th></tr></thead><tbody><tr v-for="d in filtered" :key="d.id"><td><RouterLink class="document-number" :to="`/documents/${d.id}`">{{ d.number }}</RouterLink></td><td><span :class="['pill',d.movement.kind]">{{ d.title }}</span></td><td>{{ d.movement.product_name }}</td><td>{{ d.movement.partner_name || '—' }}</td><td class="muted">{{ dateTime(d.created_at) }}</td><td class="numeric">{{ money(d.movement.total) }}</td><td><RouterLink :to="`/documents/${d.id}`" class="btn secondary compact">Переглянути</RouterLink></td></tr></tbody></table></div></div></section>
</template>
