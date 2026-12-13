<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, setSession } from '../api.js'
import '../styles/login.css'

const router = useRouter()
const username = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)
async function login() {
  busy.value = true
  error.value = ''
  try { setSession(await api('/auth/login', { method: 'POST', body: { username: username.value, password: password.value } })); await router.replace('/') }
  catch (e) { error.value = e.message }
  finally { busy.value = false }
}
</script>

<template>
  <div class="login-page"><div class="login-aside"><div class="login-brand"><span>S</span> Stockroom</div><div class="login-pitch"><div class="login-kicker">ЄДИНИЙ ПРОСТІР ДЛЯ СКЛАДУ</div><h1>Склад під контролем.</h1><p>Облік товарів, рух запасів, контрагенти та звітність в одній системі.</p><div class="login-line"></div><span>Управління запасами · REST API · MySQL</span></div><small>Stockroom / Система складського обліку</small></div><div class="login-main"><form class="login-form" @submit.prevent="login"><div class="login-kicker">АВТОРИЗАЦІЯ</div><h1>Вхід до системи</h1><p class="muted">Використайте обліковий запис, створений адміністратором.</p><div v-if="error" class="alert" role="alert">{{ error }}</div><label class="field"><span>Логін</span><input v-model="username" autocomplete="username" required maxlength="80" placeholder="Ваш логін" /></label><label class="field"><span>Пароль</span><input v-model="password" type="password" autocomplete="current-password" required maxlength="128" placeholder="Ваш пароль" /></label><button type="submit" class="btn primary" :disabled="busy">{{ busy ? 'Вхід…' : 'Увійти' }}</button></form></div></div>
</template>
