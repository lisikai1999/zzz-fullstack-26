<template>
  <div>
    <el-row :gutter="16" style="margin-bottom: 16px">
      <el-col :span="6">
        <el-date-picker v-model="month" type="month" value-format="YYYY-MM" placeholder="选择月份" @change="loadData" />
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-bottom: 20px">
      <el-col :span="4">
        <el-statistic title="员工人数" :value="summary.employee_count" />
      </el-col>
      <el-col :span="5">
        <el-statistic title="应发总额" :value="summary.total_gross" prefix="¥" />
      </el-col>
      <el-col :span="5">
        <el-statistic title="实发总额" :value="summary.total_net_salary" prefix="¥" />
      </el-col>
      <el-col :span="5">
        <el-statistic title="企业总成本" :value="summary.total_employer_cost" prefix="¥" />
      </el-col>
      <el-col :span="5">
        <el-statistic title="个税总额" :value="summary.total_tax" prefix="¥" />
      </el-col>
    </el-row>

    <el-row :gutter="16">
      <el-col :span="14">
        <el-card>
          <template #header><span>月度成本趋势</span></template>
          <div ref="chartRef" style="height: 320px"></div>
        </el-card>
      </el-col>
      <el-col :span="10">
        <el-card>
          <template #header><span>部门成本分布</span></template>
          <el-table :data="deptCosts" size="small" stripe>
            <el-table-column prop="department" label="部门" />
            <el-table-column prop="employee_count" label="人数" width="60" />
            <el-table-column prop="total_gross" label="应发合计" />
            <el-table-column prop="total_employer_cost" label="企业成本" />
            <el-table-column prop="avg_salary" label="人均工资" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="24">
        <el-card>
          <template #header><span>成本构成明细</span></template>
          <el-descriptions :column="3" border size="small">
            <el-descriptions-item label="应发工资总额">¥ {{ summary.total_gross }}</el-descriptions-item>
            <el-descriptions-item label="社保公积金(个人)">¥ {{ summary.total_insurance_employee }}</el-descriptions-item>
            <el-descriptions-item label="社保公积金(单位)">¥ {{ summary.total_insurance_employer }}</el-descriptions-item>
            <el-descriptions-item label="个税总额">¥ {{ summary.total_tax }}</el-descriptions-item>
            <el-descriptions-item label="实发工资总额">¥ {{ summary.total_net_salary }}</el-descriptions-item>
            <el-descriptions-item label="企业用工总成本">¥ {{ summary.total_employer_cost }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import * as echarts from 'echarts'
import api from '../api'
import type { CostSummary, DepartmentCost, MonthlyTrend } from '../types'

const month = ref('')
const chartRef = ref<HTMLElement>()
let chartInstance: echarts.ECharts | null = null

const summary = ref<CostSummary>({
  month: '',
  total_gross: '0',
  total_insurance_employee: '0',
  total_insurance_employer: '0',
  total_tax: '0',
  total_net_salary: '0',
  total_employer_cost: '0',
  employee_count: 0,
})
const deptCosts = ref<DepartmentCost[]>([])

function getTrendRange(currentMonth: string) {
  const [y, m] = currentMonth.split('-').map(Number)
  const startDate = new Date(y, m - 12, 1)
  const start = `${startDate.getFullYear()}-${String(startDate.getMonth() + 1).padStart(2, '0')}`
  return { start, end: currentMonth }
}

async function loadTrend(currentMonth: string) {
  const { start, end } = getTrendRange(currentMonth)
  const { data } = await api.get('/statistics/trends', { params: { start, end } })
  renderChart(data)
}

function renderChart(trends: MonthlyTrend[]) {
  if (!chartRef.value) return
  if (!chartInstance) {
    chartInstance = echarts.init(chartRef.value)
  }
  const months = trends.map(t => t.month)
  chartInstance.setOption({
    tooltip: { trigger: 'axis' },
    legend: { data: ['应发总额', '实发总额', '企业总成本'] },
    grid: { left: 60, right: 20, bottom: 30, top: 40 },
    xAxis: { type: 'category', data: months },
    yAxis: { type: 'value', axisLabel: { formatter: (v: number) => `¥${(v / 10000).toFixed(1)}万` } },
    series: [
      { name: '应发总额', type: 'line', data: trends.map(t => Number(t.total_gross)), smooth: true },
      { name: '实发总额', type: 'line', data: trends.map(t => Number(t.total_net)), smooth: true },
      { name: '企业总成本', type: 'line', data: trends.map(t => Number(t.total_employer_cost)), smooth: true, lineStyle: { type: 'dashed' } },
    ],
  })
}

async function loadData() {
  if (!month.value) return
  const [summaryRes, deptRes] = await Promise.all([
    api.get('/statistics/cost-summary', { params: { month: month.value } }),
    api.get('/statistics/department-cost', { params: { month: month.value } }),
  ])
  summary.value = summaryRes.data
  deptCosts.value = deptRes.data
  await nextTick()
  await loadTrend(month.value)
}

onMounted(() => {
  nextTick(() => {
    if (chartRef.value) {
      chartInstance = echarts.init(chartRef.value)
    }
  })
})
</script>
