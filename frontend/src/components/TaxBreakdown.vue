<template>
  <div class="tax-breakdown">
    <el-table :data="breakdown.steps" size="small" stripe :show-header="false">
      <el-table-column prop="label" width="200">
        <template #default="{ row }">
          <span :style="{ fontWeight: isHighlight(row.label) ? 'bold' : 'normal' }">{{ row.label }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="value">
        <template #default="{ row }">
          <span :style="{ fontWeight: isHighlight(row.label) ? 'bold' : 'normal', color: isHighlight(row.label) ? '#e6a23c' : '' }">
            {{ formatValue(row) }}
          </span>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup lang="ts">
import type { TaxBreakdown } from '../types'

const props = defineProps<{ breakdown: TaxBreakdown }>()

function isHighlight(label: string) {
  return label.includes('本月应扣') || label.includes('适用税率')
}

function formatValue(row: { label: string; value: string }) {
  if (row.label.includes('税率')) {
    const rate = parseFloat(row.value) * 100
    return `${rate}%`
  }
  return `${row.value} 元`
}
</script>

<style scoped>
.tax-breakdown {
  border: 1px solid #ebeef5;
  border-radius: 4px;
  padding: 8px;
}
</style>
