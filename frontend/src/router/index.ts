import { createRouter, createWebHistory } from 'vue-router'

import MonitoringView from '../views/MonitoringView.vue'
import BenchmarkView from '../views/BenchmarkView.vue'
import ResultsView from '../views/ResultsView.vue'
import BenchmarkDetailView from '../views/BenchmarkDetailView.vue'
import GamingView from '../views/GamingView.vue'
import GamingDetailView from '../views/GamingDetailView.vue'
import OverlayView from '../views/OverlayView.vue'
import GenerationOverlayView from '../views/GenerationOverlayView.vue'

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
    {
      path: '/gaming',
      name: 'gaming',
      component: GamingView,
    },
    {
      path: '/gaming/:id',
      name: 'gaming-detail',
      component: GamingDetailView,
      props: true,
    },
    {
      path: '/overlay',
      name: 'overlay',
      component: OverlayView,
    },
    {
      path: '/overlay/generation',
      name: 'generation-overlay',
      component: GenerationOverlayView,
    },
  ],
})

export default router