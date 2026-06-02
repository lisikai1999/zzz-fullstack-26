<template>
  <div>
    <el-card>
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center">
          <span>工资条预览</span>
          <el-date-picker v-model="month" type="month" value-format="YYYY-MM" placeholder="选择月份" @change="loadPayslips" />
        </div>
      </template>

      <el-table :data="payslips" stripe @row-click="showDetail">
        <el-table-column prop="employee_no" label="工号" width="90" />
        <el-table-column prop="employee_name" label="姓名" width="80" />
        <el-table-column prop="department" label="部门" width="100" />
        <el-table-column prop="gross_income" label="应发" width="100" />
        <el-table-column prop="total_insurance_employee" label="社保(个人)" width="100" />
        <el-table-column prop="tax" label="个税" width="90" />
        <el-table-column prop="other_deductions" label="其他扣除" width="90" />
        <el-table-column prop="net_salary" label="实发" width="100" />
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <el-button link type="primary" @click.stop="showDetail(row)">明细</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="payslips.length === 0" description="暂无数据，请先批量算薪" />
    </el-card>

    <!-- Detail Drawer -->
    <el-drawer v-model="drawerVisible" :title="`工资条明细 - ${currentPayslip?.employee_name}`" size="600px">
      <template v-if="currentPayslip?.detail">
        <h4>收入项目</h4>
        <el-table :data="currentPayslip.detail.income_items" size="small" stripe>
          <el-table-column prop="name" label="项目" />
          <el-table-column prop="amount" label="金额" />
          <el-table-column label="计税">
            <template #default="{ row }">{{ row.taxable ? '是' : '否' }}</template>
          </el-table-column>
        </el-table>

        <h4 style="margin-top: 20px">五险一金（个人）</h4>
        <el-table :data="currentPayslip.detail.insurance_items" size="small" stripe>
          <el-table-column prop="name" label="项目" />
          <el-table-column prop="base" label="基数" />
          <el-table-column prop="employee_rate" label="比例" />
          <el-table-column prop="employee_amount" label="个人缴" />
          <el-table-column prop="employer_amount" label="单位缴" />
        </el-table>
        <p style="font-size: 13px; color: #606266">
          个人合计: {{ currentPayslip.detail.insurance_total_employee }} |
          单位合计: {{ currentPayslip.detail.insurance_total_employer }}
        </p>

        <h4 style="margin-top: 20px">专项附加扣除</h4>
        <el-table v-if="currentPayslip.detail.special_deductions.length" :data="currentPayslip.detail.special_deductions" size="small" stripe>
          <el-table-column prop="type" label="类型" />
          <el-table-column prop="amount" label="月扣除额" />
          <el-table-column prop="description" label="说明" />
        </el-table>
        <p v-else style="color: #909399; font-size: 13px">无专项附加扣除</p>

        <h4 style="margin-top: 20px">
          个税计算过程
          <el-button link type="primary" @click="taxExpanded = !taxExpanded">
            {{ taxExpanded ? '收起' : '展开' }}
          </el-button>
        </h4>
        <TaxBreakdown v-if="taxExpanded" :breakdown="currentPayslip.detail.tax_breakdown" />
        <p v-else style="font-size: 14px; color: #303133">
          本月个税: <strong>{{ currentPayslip.detail.tax_breakdown.current_month_tax }}</strong> 元
          （税率 {{ currentPayslip.detail.tax_breakdown.applicable_rate }}）
        </p>

        <h4 v-if="currentPayslip.detail.other_deductions.length" style="margin-top: 20px">其他扣除</h4>
        <el-table v-if="currentPayslip.detail.other_deductions.length" :data="currentPayslip.detail.other_deductions" size="small" stripe>
          <el-table-column prop="name" label="项目" />
          <el-table-column prop="amount" label="金额" />
        </el-table>

        <el-divider />
        <el-descriptions :column="2" border size="small">
          <el-descriptions-item label="应发工资">{{ currentPayslip.gross_income }}</el-descriptions-item>
          <el-descriptions-item label="实发工资">{{ currentPayslip.net_salary }}</el-descriptions-item>
          <el-descriptions-item label="企业总成本">{{ currentPayslip.employer_cost }}</el-descriptions-item>
        </el-descriptions>
      </template>
    </el-drawer>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import api from '../api'
import type { Payslip } from '../types'
import TaxBreakdown from '../components/TaxBreakdown.vue'

const month = ref('')
const payslips = ref<Payslip[]>([])
const drawerVisible = ref(false)
const currentPayslip = ref<Payslip | null>(null)
const taxExpanded = ref(false)

async function loadPayslips() {
  if (!month.value) return
  const { data } = await api.get('/payroll/payslips', { params: { month: month.value } })
  payslips.value = data
}

function showDetail(row: Payslip) {
  currentPayslip.value = row
  taxExpanded.value = false
  drawerVisible.value = true
}
</script>
