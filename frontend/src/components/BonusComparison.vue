<template>
  <div class="bonus-comparison">
    <el-descriptions :column="2" border>
      <el-descriptions-item label="奖金金额">¥ {{ result.bonus_amount }}</el-descriptions-item>
      <el-descriptions-item label="节税金额">
        <span style="color: #67c23a; font-weight: bold">¥ {{ result.tax_saved }}</span>
      </el-descriptions-item>
    </el-descriptions>

    <el-row :gutter="16" style="margin-top: 16px">
      <el-col :span="12">
        <el-card :class="{ chosen: result.chosen_method === 'separate' }" shadow="hover">
          <template #header>
            <div style="display: flex; justify-content: space-between">
              <span>单独计税</span>
              <el-tag v-if="result.chosen_method === 'separate'" type="success">推荐</el-tag>
            </div>
          </template>
          <p style="font-size: 24px; font-weight: bold; margin: 0">¥ {{ result.separate_tax }}</p>
          <p style="color: #909399; font-size: 13px; margin-top: 8px">
            按全年一次性奖金单独计算，奖金÷12确定税率档
          </p>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card :class="{ chosen: result.chosen_method === 'consolidated' }" shadow="hover">
          <template #header>
            <div style="display: flex; justify-content: space-between">
              <span>并入综合所得</span>
              <el-tag v-if="result.chosen_method === 'consolidated'" type="success">推荐</el-tag>
            </div>
          </template>
          <p style="font-size: 24px; font-weight: bold; margin: 0">¥ {{ result.consolidated_tax }}</p>
          <p style="color: #909399; font-size: 13px; margin-top: 8px">
            将奖金并入年度综合所得，计算边际增加税额
          </p>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import type { BonusResult } from '../types'
defineProps<{ result: BonusResult }>()
</script>

<style scoped>
.chosen {
  border: 2px solid #67c23a;
}
</style>
