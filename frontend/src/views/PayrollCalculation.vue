<template>
  <el-card>
    <template #header>
      <div style="display: flex; justify-content: space-between; align-items: center">
        <span>批量算薪</span>
        <div>
          <el-date-picker v-model="month" type="month" value-format="YYYY-MM" placeholder="选择月份" style="margin-right: 12px" />
          <el-button type="primary" :loading="calculating" @click="runCalculation">
            开始计算
          </el-button>
        </div>
      </div>
    </template>

    <el-alert v-if="result" :title="`计算完成：共 ${result.count} 人`" type="success" show-icon style="margin-bottom: 16px" />

    <el-table v-if="result" :data="result.results" stripe>
      <el-table-column prop="employee_no" label="工号" width="90" />
      <el-table-column prop="employee_name" label="姓名" width="80" />
      <el-table-column prop="department" label="部门" width="100" />
      <el-table-column prop="gross_income" label="应发工资" width="110" />
      <el-table-column prop="total_insurance_employee" label="社保公积金(个人)" width="140" />
      <el-table-column prop="tax" label="个税" width="100" />
      <el-table-column prop="net_salary" label="实发工资" width="110" />
      <el-table-column prop="employer_cost" label="企业成本" width="110" />
      <el-table-column label="状态" width="80">
        <template #default="{ row }">
          <el-tag v-if="row.error" type="danger">失败</el-tag>
          <el-tag v-else type="success">成功</el-tag>
        </template>
      </el-table-column>
    </el-table>

    <el-empty v-if="!result" description="请选择月份并点击开始计算" />
  </el-card>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import api from '../api'
import { ElMessage, ElMessageBox } from 'element-plus'

const month = ref('')
const calculating = ref(false)
const result = ref<any>(null)

async function runCalculation() {
  if (!month.value) {
    ElMessage.warning('请选择月份')
    return
  }
  // Check if records already exist for this month
  try {
    const { data: existing } = await api.get('/payroll/payslips', { params: { month: month.value } })
    if (existing && existing.length > 0) {
      await ElMessageBox.confirm(
        `${month.value} 已有 ${existing.length} 条工资记录，重新计算将覆盖现有数据，是否继续？`,
        '确认覆盖',
        { confirmButtonText: '确认覆盖', cancelButtonText: '取消', type: 'warning' }
      )
    }
  } catch (e: any) {
    if (e === 'cancel' || e?.toString?.().includes('cancel')) return
  }
  calculating.value = true
  try {
    const { data } = await api.post('/payroll/batch-calculate', { month: month.value })
    result.value = data
    ElMessage.success(`计算完成，共 ${data.count} 人`)
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '计算失败')
  } finally {
    calculating.value = false
  }
}
</script>
