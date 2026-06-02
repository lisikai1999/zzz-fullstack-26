<template>
  <el-card>
    <template #header><span>五险一金配置</span></template>
    <el-table :data="configs" stripe>
      <el-table-column prop="name" label="名称" width="120" />
      <el-table-column prop="code" label="编码" width="130" />
      <el-table-column label="个人比例" width="120">
        <template #default="{ row }">
          <el-input v-model="row.employee_rate" size="small" @change="updateConfig(row)" />
        </template>
      </el-table-column>
      <el-table-column label="单位比例" width="120">
        <template #default="{ row }">
          <el-input v-model="row.employer_rate" size="small" @change="updateConfig(row)" />
        </template>
      </el-table-column>
      <el-table-column label="基数下限" width="120">
        <template #default="{ row }">
          <el-input v-model="row.base_min" size="small" @change="updateConfig(row)" />
        </template>
      </el-table-column>
      <el-table-column label="基数上限" width="120">
        <template #default="{ row }">
          <el-input v-model="row.base_max" size="small" @change="updateConfig(row)" />
        </template>
      </el-table-column>
      <el-table-column prop="effective_date" label="生效日期" width="110" />
      <el-table-column prop="city" label="城市" />
    </el-table>
    <p style="color: #909399; margin-top: 12px; font-size: 13px">
      说明：个人比例为0表示该项不从工资扣除（如工伤、生育保险）。比例用小数表示，如8%填0.08。
    </p>
  </el-card>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../api'
import type { InsuranceConfig } from '../types'
import { ElMessage } from 'element-plus'

const configs = ref<InsuranceConfig[]>([])

async function loadConfigs() {
  const { data } = await api.get('/insurance/config')
  configs.value = data
}

async function updateConfig(row: InsuranceConfig) {
  await api.put(`/insurance/config/${row.id}`, {
    employee_rate: row.employee_rate,
    employer_rate: row.employer_rate,
    base_min: row.base_min,
    base_max: row.base_max,
  })
  ElMessage.success('已保存')
}

onMounted(loadConfigs)
</script>
