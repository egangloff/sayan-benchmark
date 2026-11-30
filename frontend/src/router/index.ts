import { createRouter, createWebHistory } from 'vue-router'

import MonitoringView from '../views/MonitoringView.vue'
import BenchmarkView from '../views/BenchmarkView.vue'
import ResultsView from '../views/ResultsView.vue'
import BenchmarkDetailView from '../views/BenchmarkDetailView.vue'

const router = createRouter({
  history: createWebHistory(),

  routes: [
    {
      path: '/',
      name: 'monitoring',
      component: MonitoringView,
    },
    {
      path: '/benchmark',
      name: 'benchmark',
      component: BenchmarkView,
    },
    {
      path: '/results',
      name: 'results',
      component: ResultsView,
    },
    {
      path: '/results/:id',
      name: 'benchmark-detail',
      component: BenchmarkDetailView,
      props: true,
    },
  ],
})

export default router