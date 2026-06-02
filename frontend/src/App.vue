<template>
  <el-container style="height: 100vh">
    <el-aside width="200px" style="background: #304156">
      <div style="padding: 20px; color: #fff; font-size: 16px; font-weight: bold; text-align: center">
        薪酬计算引擎
      </div>
      <el-menu
        :default-active="route.path"
        router
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409EFF"
      >
        <el-menu-item index="/employees">
          <span>员工管理</span>
        </el-menu-item>
        <el-menu-item index="/salary-items">
          <span>薪资项配置</span>
        </el-menu-item>
        <el-menu-item index="/insurance-config">
          <span>五险一金配置</span>
        </el-menu-item>
        <el-menu-item index="/payroll">
          <span>批量算薪</span>
        </el-menu-item>
        <el-menu-item index="/payslips">
          <span>工资条预览</span>
        </el-menu-item>
        <el-menu-item index="/bonus">
          <span>年终奖计算</span>
        </el-menu-item>
        <el-menu-item index="/dashboard">
          <span>成本看板</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-main style="padding: 20px; background: #f5f7fa">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup lang="ts">
import { useRoute } from 'vue-router'
const route = useRoute()
</script>

<style>
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}
</style>
