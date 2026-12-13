<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { session, clearSession } from './api.js'
import { roleNames } from './utils.js'

const route = useRoute()
const router = useRouter()
const mobileOpen = ref(false)
const links = computed(() => [
  { to: '/', title: 'Огляд', icon: '▦' },
  { to: '/products', title: 'Товари', icon: '▤' },
  { to: '/movements', title: 'Рух товарів', icon: '⇄' },
  { to: '/partners', title: 'Контрагенти', icon: '◇' },
  { to: '/documents', title: 'Документи', icon: '▧' },
  { to: '/reports', title: 'Звіти', icon: '▥' },
  { to: '/notifications', title: 'Сповіщення', icon: '◉' },
  ...(session.user?.role === 'admin' ? [{ to: '/admin', title: 'Адміністрування', icon: '⚙' }] : [])
])
watch(() => route.path, () => { mobileOpen.value = false })
function logout() { clearSession(); router.replace('/login') }
</script>

<template>
  <RouterView v-if="route.meta.public || !session.user" />
  <div v-else class="app-shell">
    <aside :class="['sidebar', { 'sidebar-open': mobileOpen }]">
      <div class="brand"><span class="brand-mark">S</span><div><strong>Stockroom</strong><small>СКЛАДСЬКИЙ ОБЛІК</small></div></div>
      <div class="nav-label">РОБОЧИЙ ПРОСТІР</div>
      <nav class="sidebar-nav">
        <RouterLink v-for="link in links" :key="link.to" :to="link.to" :class="{ 'active-link': link.to === '/' ? route.path === '/' : route.path.startsWith(link.to) }"><span class="nav-icon" aria-hidden="true">{{ link.icon }}</span>{{ link.title }}</RouterLink>
      </nav>
      <div class="sidebar-footer"><span class="avatar">{{ session.user.username.slice(0, 2).toUpperCase() }}</span><div class="account"><strong>{{ session.user.username }}</strong><small>{{ roleNames[session.user.role] }}</small></div><button class="logout" title="Вийти" aria-label="Вийти" @click="logout">↪</button></div>
    </aside>
    <div v-if="mobileOpen" class="mobile-overlay" @click="mobileOpen = false"></div>
    <main class="main-shell">
      <header class="topbar"><div class="topbar-left"><button class="menu-toggle btn secondary" aria-label="Меню" @click="mobileOpen = !mobileOpen">☰</button><span class="breadcrumb">Stockroom <span>/</span> {{ route.meta.title }}</span></div><span class="workspace-label"><i></i> Робочий простір</span></header>
      <div class="content"><RouterView :key="route.fullPath" /></div>
    </main>
  </div>
</template>
