<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../api.js'
import { dateTime, money, number } from '../utils.js'
import '../styles/document-detail.css'

const route = useRoute(), doc = ref(null), error = ref(''), busy = ref(true)
async function load() { busy.value = true; error.value = ''; try { doc.value = await api(`/documents/${route.params.id}`) } catch (e) { error.value = e.message } finally { busy.value = false } }
const print = () => window.print()
onMounted(load)
</script>

<template>
  <section class="document-detail-page"><div class="page-heading no-print"><div><RouterLink to="/documents" class="small">← Назад до документів</RouterLink><h1>Перегляд документа</h1></div><button v-if="doc" class="btn primary" @click="print">Друк / Зберегти PDF</button></div><div v-if="error" class="alert" role="alert">{{ error }}</div><div v-if="busy" class="loading">Завантаження…</div><article v-else-if="doc" class="document-sheet"><div class="document-top"><div><div class="document-brand">STOCKROOM / СКЛАД</div><h2>{{ doc.title }}</h2><div class="document-ref">№ {{ doc.number }}</div></div><div class="document-date">Дата складання<br /><strong>{{ dateTime(doc.created_at) }} UTC</strong></div></div><div class="document-meta"><div><span>{{ doc.movement.kind === 'receipt' ? 'Постачальник' : doc.movement.kind === 'shipment' ? 'Отримувач' : 'Операція' }}</span><strong>{{ doc.movement.partner_name || 'Внутрішнє списання' }}</strong></div><div><span>Відповідальний працівник</span><strong>{{ doc.movement.operator_name }}</strong></div></div><div class="table-wrap"><table class="data-table document-items"><thead><tr><th>№</th><th>Артикул</th><th>Назва</th><th class="numeric">К-сть, шт.</th><th class="numeric">Ціна, грн</th><th class="numeric">Сума, грн</th></tr></thead><tbody><tr><td>1</td><td>{{ doc.movement.product_sku }}</td><td class="wrap">{{ doc.movement.product_name }}</td><td class="numeric">{{ number(doc.movement.quantity) }}</td><td class="numeric">{{ money(doc.movement.unit_price) }}</td><td class="numeric">{{ money(doc.movement.total) }}</td></tr></tbody></table></div><div class="document-total"><span>Усього за обліковою ціною</span><strong>{{ money(doc.movement.total) }}</strong></div><div class="document-note"><strong>{{ doc.movement.kind === 'write_off' ? 'Причина списання' : 'Примітка' }}</strong><p>{{ doc.movement.note || '—' }}</p></div><div class="document-signatures"><div><span>Відповідальна особа</span><div></div><small>Підпис</small></div><div><span>{{ doc.movement.kind === 'write_off' ? 'Член комісії' : 'Представник контрагента' }}</span><div></div><small>Підпис</small></div></div><p class="document-footnote">Документ внутрішнього складського обліку. Автоматично сформовано системою Stockroom.</p></article></section>
</template>
