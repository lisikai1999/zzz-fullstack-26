<template>
  <el-card>
    <template #header>
      <div style="display: flex; justify-content: space-between; align-items: center">
        <span>薪资项配置</span>
        <el-button type="primary" @click="openAdd">新增薪资项</el-button>
      </div>
    </template>
    <el-table :data="items" stripe>
      <el-table-column prop="code" label="编码" width="160" />
      <el-table-column prop="name" label="名称" width="120" />
      <el-table-column prop="category" label="类别" width="80">
        <template #default="{ row }">
          <el-tag :type="row.category === 'income' ? 'success' : 'danger'">
            {{ row.category === 'income' ? '收入' : '扣除' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="是否计税" width="90">
        <template #default="{ row }">{{ row.is_taxable ? '是' : '否' }}</template>
      </el-table-column>
      <el-table-column label="纳入社保基数" width="110">
        <template #default="{ row }">{{ row.is_insurance_base ? '是' : '否' }}</template>
      </el-table-column>
      <el-table-column prop="sort_order" label="排序" width="60" />
      <el-table-column prop="description" label="描述" />
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button size="small" @click="openEdit(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="deleteItem(row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showDialog" :title="editingId ? '编辑薪资项' : '新增薪资项'" width="500">
      <el-form :model="form" label-width="100px">
        <el-form-item label="编码"><el-input v-model="form.code" :disabled="!!editingId" /></el-form-item>
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="类别">
          <el-select v-model="form.category">
            <el-option label="收入" value="income" />
            <el-option label="扣除" value="deduction" />
          </el-select>
        </el-form-item>
        <el-form-item label="是否计税"><el-switch v-model="form.is_taxable" /></el-form-item>
        <el-form-item label="纳入社保基数"><el-switch v-model="form.is_insurance_base" /></el-form-item>
        <el-form-item label="排序"><el-input-number v-model="form.sort_order" :min="0" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../api'
import type { SalaryItem } from '../types'
import { ElMessage } from 'element-plus'

const items = ref<SalaryItem[]>([])
const showDialog = ref(false)
const editingId = ref<number | null>(null)
const form = ref({ code: '', name: '', category: 'income', is_taxable: true, is_insurance_base: false, sort_order: 0, description: '' })

async function loadItems() {
  const { data } = await api.get('/salary-items')
  items.value = data
}

function openAdd() {
  editingId.value = null
  form.value = { code: '', name: '', category: 'income', is_taxable: true, is_insurance_base: false, sort_order: 0, description: '' }
  showDialog.value = true
}

function openEdit(row: SalaryItem) {
  editingId.value = row.id
  form.value = {
    code: row.code,
    name: row.name,
    category: row.category,
    is_taxable: !!row.is_taxable,
    is_insurance_base: !!row.is_insurance_base,
    sort_order: row.sort_order,
    description: row.description || '',
  }
  showDialog.value = true
}

async function submitForm() {
  if (editingId.value) {
    await api.put(`/salary-items/${editingId.value}`, {
      name: form.value.name,
      category: form.value.category,
      is_taxable: form.value.is_taxable,
      is_insurance_base: form.value.is_insurance_base,
      sort_order: form.value.sort_order,
      description: form.value.description,
    })
    ElMessage.success('更新成功')
  } else {
    await api.post('/salary-items', form.value)
    ElMessage.success('添加成功')
  }
  showDialog.value = false
  loadItems()
}

async function deleteItem(id: number) {
  await api.delete(`/salary-items/${id}`)
  loadItems()
}

onMounted(loadItems)
</script>
