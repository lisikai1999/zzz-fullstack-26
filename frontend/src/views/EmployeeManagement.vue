<template>
  <div>
    <el-card>
      <template #header>
        <div style="display: flex; justify-content: space-between; align-items: center">
          <span>员工管理</span>
          <el-button type="primary" @click="openAddDialog">新增员工</el-button>
        </div>
      </template>
      <el-table :data="employees" stripe>
        <el-table-column prop="employee_no" label="工号" width="100" />
        <el-table-column prop="name" label="姓名" width="100" />
        <el-table-column prop="department" label="部门" width="120" />
        <el-table-column prop="hire_date" label="入职日期" width="120" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'">
              {{ row.status === 'active' ? '在职' : '离职' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button size="small" @click="editEmployee(row)">编辑</el-button>
            <el-button size="small" @click="setupSalary(row)">配薪</el-button>
            <el-button size="small" type="danger" @click="deleteEmployee(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- Add/Edit Dialog -->
    <el-dialog v-model="showForm" :title="editingId ? '编辑员工' : '新增员工'" width="500">
      <el-form :model="form" label-width="80px">
        <el-form-item label="工号"><el-input v-model="form.employee_no" :disabled="!!editingId" /></el-form-item>
        <el-form-item label="姓名"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="部门"><el-input v-model="form.department" /></el-form-item>
        <el-form-item label="身份证号"><el-input v-model="form.id_card" /></el-form-item>
        <el-form-item label="入职日期"><el-date-picker v-model="form.hire_date" value-format="YYYY-MM-DD" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showForm = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>

    <!-- Salary Setup Dialog -->
    <el-dialog v-model="showSalary" :title="`配薪 - ${currentEmployee?.name}`" width="700">
      <el-form label-width="100px">
        <el-form-item label="生效月份">
          <el-date-picker v-model="salaryMonth" type="month" value-format="YYYY-MM" @change="loadExistingValues" />
        </el-form-item>
        <el-form-item label="社保基数">
          <el-input v-model="insuranceBase" placeholder="社保缴费基数" />
        </el-form-item>
        <el-form-item label="公积金基数">
          <el-input v-model="housingFundBase" placeholder="公积金缴费基数" />
        </el-form-item>
        <el-divider>薪资项目</el-divider>
        <el-form-item v-for="item in salaryItems" :key="item.id" :label="item.name">
          <el-input v-model="salaryValues[item.id]" placeholder="0" style="width: 200px" />
          <el-tag v-if="item.is_taxable" type="warning" style="margin-left: 8px">计税</el-tag>
        </el-form-item>

        <el-divider>专项附加扣除</el-divider>
        <el-table :data="specialDeductions" size="small" style="margin-bottom: 12px">
          <el-table-column prop="deduction_type" label="类型" width="140">
            <template #default="{ row }">{{ deductionTypeLabel(row.deduction_type) }}</template>
          </el-table-column>
          <el-table-column prop="monthly_amount" label="月扣除额" width="100" />
          <el-table-column prop="start_month" label="起始月" width="100" />
          <el-table-column prop="end_month" label="截止月" width="100">
            <template #default="{ row }">{{ row.end_month || '至今' }}</template>
          </el-table-column>
          <el-table-column prop="description" label="说明" />
          <el-table-column label="操作" width="70">
            <template #default="{ row }">
              <el-button link type="danger" size="small" @click="deleteDeduction(row.id)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>

        <el-form :model="deductionForm" :inline="true" size="small">
          <el-form-item>
            <el-select v-model="deductionForm.deduction_type" placeholder="类型" style="width: 130px">
              <el-option label="子女教育" value="children_education" />
              <el-option label="继续教育" value="continuing_education" />
              <el-option label="大病医疗" value="medical" />
              <el-option label="住房贷款利息" value="housing_loan" />
              <el-option label="住房租金" value="housing_rent" />
              <el-option label="赡养老人" value="elderly_care" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-input v-model="deductionForm.monthly_amount" placeholder="月额" style="width: 90px" />
          </el-form-item>
          <el-form-item>
            <el-date-picker v-model="deductionForm.start_month" type="month" value-format="YYYY-MM" placeholder="起始月" style="width: 130px" />
          </el-form-item>
          <el-form-item>
            <el-input v-model="deductionForm.description" placeholder="说明" style="width: 100px" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" size="small" @click="addDeduction">添加</el-button>
          </el-form-item>
        </el-form>
      </el-form>
      <template #footer>
        <el-button @click="showSalary = false">取消</el-button>
        <el-button type="primary" @click="submitSalary">保存薪资</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../api'
import type { Employee, SalaryItem } from '../types'
import { ElMessage } from 'element-plus'

const employees = ref<Employee[]>([])
const showForm = ref(false)
const editingId = ref<number | null>(null)
const showSalary = ref(false)
const currentEmployee = ref<Employee | null>(null)
const salaryItems = ref<SalaryItem[]>([])
const salaryValues = ref<Record<number, string>>({})
const salaryMonth = ref('')
const insuranceBase = ref('')
const housingFundBase = ref('')
const form = ref({ employee_no: '', name: '', department: '', id_card: '', hire_date: '' })

const specialDeductions = ref<any[]>([])
const deductionForm = ref({ deduction_type: '', monthly_amount: '', start_month: '', description: '' })

const DEDUCTION_LABELS: Record<string, string> = {
  children_education: '子女教育',
  continuing_education: '继续教育',
  medical: '大病医疗',
  housing_loan: '住房贷款利息',
  housing_rent: '住房租金',
  elderly_care: '赡养老人',
}

function deductionTypeLabel(type: string) {
  return DEDUCTION_LABELS[type] || type
}

async function loadEmployees() {
  const { data } = await api.get('/employees')
  employees.value = data
}

function openAddDialog() {
  editingId.value = null
  form.value = { employee_no: '', name: '', department: '', id_card: '', hire_date: '' }
  showForm.value = true
}

function editEmployee(row: Employee) {
  editingId.value = row.id
  form.value = { employee_no: row.employee_no, name: row.name, department: row.department || '', id_card: row.id_card || '', hire_date: row.hire_date || '' }
  showForm.value = true
}

async function submitForm() {
  if (editingId.value) {
    await api.put(`/employees/${editingId.value}`, {
      name: form.value.name,
      department: form.value.department,
      id_card: form.value.id_card,
      hire_date: form.value.hire_date,
    })
    ElMessage.success('更新成功')
  } else {
    await api.post('/employees', form.value)
    ElMessage.success('添加成功')
  }
  showForm.value = false
  form.value = { employee_no: '', name: '', department: '', id_card: '', hire_date: '' }
  editingId.value = null
  loadEmployees()
}

async function deleteEmployee(id: number) {
  await api.delete(`/employees/${id}`)
  loadEmployees()
  ElMessage.success('已删除')
}

async function setupSalary(row: Employee) {
  currentEmployee.value = row
  const { data } = await api.get('/salary-items')
  salaryItems.value = data
  salaryValues.value = {}
  insuranceBase.value = ''
  housingFundBase.value = ''
  salaryMonth.value = ''
  await loadSpecialDeductions()
  showSalary.value = true
}

async function loadExistingValues() {
  if (!currentEmployee.value || !salaryMonth.value) return
  const empId = currentEmployee.value.id
  const { data: svData } = await api.get(`/employees/${empId}/salary-values`, { params: { month: salaryMonth.value } })
  salaryValues.value = {}
  for (const sv of svData) {
    salaryValues.value[sv.salary_item_id] = sv.amount
  }
  const { data: baseData } = await api.get(`/employees/${empId}/insurance-base`, { params: { month: salaryMonth.value } })
  if (baseData) {
    insuranceBase.value = baseData.insurance_base || ''
    housingFundBase.value = baseData.housing_fund_base || ''
  } else {
    insuranceBase.value = ''
    housingFundBase.value = ''
  }
}

async function loadSpecialDeductions() {
  if (!currentEmployee.value) return
  const { data } = await api.get(`/employees/${currentEmployee.value.id}/special-deductions`)
  specialDeductions.value = data
}

async function addDeduction() {
  if (!currentEmployee.value || !deductionForm.value.deduction_type || !deductionForm.value.monthly_amount || !deductionForm.value.start_month) {
    ElMessage.warning('请填写完整扣除信息')
    return
  }
  await api.post(`/employees/${currentEmployee.value.id}/special-deductions`, deductionForm.value)
  deductionForm.value = { deduction_type: '', monthly_amount: '', start_month: '', description: '' }
  await loadSpecialDeductions()
  ElMessage.success('已添加')
}

async function deleteDeduction(deductionId: number) {
  if (!currentEmployee.value) return
  await api.delete(`/employees/${currentEmployee.value.id}/special-deductions/${deductionId}`)
  await loadSpecialDeductions()
}

async function submitSalary() {
  if (!currentEmployee.value || !salaryMonth.value) return
  const values = Object.entries(salaryValues.value)
    .filter(([_, v]) => v && v !== '0')
    .map(([id, amount]) => ({ salary_item_id: Number(id), amount, effective_month: salaryMonth.value }))
  await api.post(`/employees/${currentEmployee.value.id}/salary-values`, values)
  if (insuranceBase.value || housingFundBase.value) {
    await api.post(`/employees/${currentEmployee.value.id}/insurance-base`, {
      insurance_base: insuranceBase.value || '0',
      housing_fund_base: housingFundBase.value || '0',
      effective_month: salaryMonth.value,
    })
  }
  showSalary.value = false
  ElMessage.success('配薪成功')
}

onMounted(loadEmployees)
</script>
