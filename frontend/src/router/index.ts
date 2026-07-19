import { createRouter, createWebHistory } from 'vue-router'
import MainLayout from '@/layouts/MainLayout.vue'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      component: MainLayout,
      children: [
        { path: '', redirect: '/query' },
        {
          path: 'query',
          name: 'query',
          component: () => import('@/views/query/QueryView.vue'),
          meta: { title: '智能查询' },
        },
        {
          path: 'executions/:executionId',
          name: 'execution',
          component: () => import('@/views/execution/ExecutionView.vue'),
          meta: { title: '执行过程' },
        },
        {
          path: 'executions/:executionId/results',
          name: 'result',
          component: () => import('@/views/result/ResultView.vue'),
          meta: { title: '查询结果' },
        },
        {
          path: 'subscriptions',
          name: 'subscriptions',
          component: () => import('@/views/subscription/SubscriptionView.vue'),
          meta: { title: '订阅管理' },
        },
      ],
    },
    { path: '/:pathMatch(.*)*', redirect: '/query' },
  ],
})

router.afterEach((to) => {
  document.title = `${String(to.meta.title ?? 'TenderFusion')} · TenderFusion`
})
