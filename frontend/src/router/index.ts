import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', redirect: '/employees' },
  { path: '/employees', component: () => import('../views/EmployeeManagement.vue') },
  { path: '/salary-items', component: () => import('../views/SalaryItemConfig.vue') },
  { path: '/insurance-config', component: () => import('../views/InsuranceConfig.vue') },
  { path: '/payroll', component: () => import('../views/PayrollCalculation.vue') },
  { path: '/payslips', component: () => import('../views/PayslipPreview.vue') },
  { path: '/bonus', component: () => import('../views/BonusCalculation.vue') },
  { path: '/dashboard', component: () => import('../views/CostDashboard.vue') },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
