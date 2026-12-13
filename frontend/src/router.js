import { createRouter, createWebHashHistory } from 'vue-router'
import { restoreSession, session } from './api.js'
import Login from './pages/Login.vue'
import Dashboard from './pages/Dashboard.vue'
import Products from './pages/Products.vue'
import Movements from './pages/Movements.vue'
import Partners from './pages/Partners.vue'
import Documents from './pages/Documents.vue'
import DocumentDetail from './pages/DocumentDetail.vue'
import Reports from './pages/Reports.vue'
import Notifications from './pages/Notifications.vue'
import Admin from './pages/Admin.vue'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/login', component: Login, meta: { public: true, title: 'Вхід' } },
    { path: '/', component: Dashboard, meta: { title: 'Огляд складу' } },
    { path: '/products', component: Products, meta: { title: 'Товари' } },
    { path: '/movements', component: Movements, meta: { title: 'Рух товарів' } },
    { path: '/partners', component: Partners, meta: { title: 'Контрагенти' } },
    { path: '/documents', component: Documents, meta: { title: 'Документи' } },
    { path: '/documents/:id', component: DocumentDetail, meta: { title: 'Перегляд документа' } },
    { path: '/reports', component: Reports, meta: { title: 'Звіти' } },
    { path: '/notifications', component: Notifications, meta: { title: 'Сповіщення' } },
    { path: '/admin', component: Admin, meta: { title: 'Адміністрування', admin: true } },
    { path: '/:pathMatch(.*)*', redirect: '/' }
  ],
  scrollBehavior: () => ({ top: 0 })
})

router.beforeEach(async to => {
  const authenticated = await restoreSession()
  if (!to.meta.public && !authenticated) return '/login'
  if (to.meta.public && authenticated) return '/'
  if (to.meta.admin && session.user?.role !== 'admin') return '/'
})

router.afterEach(to => { document.title = `${to.meta.title || 'Склад'} | Stockroom` })
export default router
