import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../api'
import type { Payslip, CostSummary } from '../types'

export const usePayrollStore = defineStore('payroll', () => {
  const currentMonth = ref('')
  const payslips = ref<Payslip[]>([])
  const costSummary = ref<CostSummary | null>(null)

  async function loadPayslips(month: string) {
    currentMonth.value = month
    const { data } = await api.get('/payroll/payslips', { params: { month } })
    payslips.value = data
  }

  async function loadCostSummary(month: string) {
    const { data } = await api.get('/statistics/cost-summary', { params: { month } })
    costSummary.value = data
  }

  return { currentMonth, payslips, costSummary, loadPayslips, loadCostSummary }
})
