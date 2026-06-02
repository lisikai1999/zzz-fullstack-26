<template>
  <el-card>
    <template #header><span>年终奖计算</span></template>

    <el-form :inline="true" :model="form" label-width="80px">
      <el-form-item label="员工">
        <el-select v-model="form.employee_id" filterable placeholder="选择员工" style="width: 180px">
          <el-option v-for="emp in employees" :key="emp.id" :label="`${emp.employee_no} ${emp.name}`" :value="emp.id" />
        </el-select>
      </el-form-item>
      <el-form-item label="年度">
        <el-date-picker v-model="form.bonus_year" type="year" value-format="YYYY" placeholder="选择年度" style="width: 120px" />
      </el-form-item>
      <el-form-item label="奖金金额">
        <el-input v-model="form.bonus_amount" placeholder="输入奖金总额" style="width: 160px" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="loading" @click="calculate">计算最优方案</el-button>
      </el-form-item>
    </el-form>

    <el-divider v-if="result" />
    <BonusComparison v-if="result" :result="result" />
    <el-empty v-if="!result" description="选择员工并输入奖金金额后点击计算" />
  </el-card>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../api'
import type { Employee, BonusResult } from '../types'
import BonusComparison from '../components/BonusComparison.vue'
import { ElMessage } from 'element-plus'

const employees = ref<Employee[]>([])
const form = ref({ employee_id: null as number | null, bonus_year: '', bonus_amount: '' })
const result = ref<BonusResult | null>(null)
const loading = ref(false)

async function loadEmployees() {
  const { data } = await api.get('/employees')
  employees.value = data
}

async function calculate() {
  if (!form.value.employee_id || !form.value.bonus_year || !form.value.bonus_amount) {
    ElMessage.warning('请填写完整信息')
    return
  }
  loading.value = true
  try {
    const { data } = await api.post('/payroll/bonus/calculate', {
      employee_id: form.value.employee_id,
      bonus_year: Number(form.value.bonus_year),
      bonus_amount: form.value.bonus_amount,
    })
    result.value = data
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '计算失败')
  } finally {
    loading.value = false
  }
}

onMounted(loadEmployees)
</script>
