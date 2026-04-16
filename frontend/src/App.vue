<template>
  <el-container class="app-container">
    <el-aside width="200px">
      <el-menu
        :default-active="$route.path"
        router
        class="app-menu"
      >
        <el-menu-item index="/">
          <el-icon><Message /></el-icon>
          <span>通知</span>
        </el-menu-item>
        <el-menu-item index="/teams">
          <el-icon><User /></el-icon>
          <span>Team 管理</span>
        </el-menu-item>
        <el-menu-item index="/ftes">
          <el-icon><Avatar /></el-icon>
          <span>FTE 管理</span>
        </el-menu-item>
        <el-menu-item index="/projects">
          <el-icon><Folder /></el-icon>
          <span>Project 管理</span>
        </el-menu-item>
        <el-menu-item index="/pioneers">
          <el-icon><DataAnalysis /></el-icon>
          <span>Pioneer 管理</span>
        </el-menu-item>
        <el-menu-item index="/roles">
          <el-icon><UserFilled /></el-icon>
          <span>Role 管理</span>
        </el-menu-item>
        <el-menu-item index="/generator">
          <el-icon><MagicStick /></el-icon>
          <span>Allocation Generator</span>
        </el-menu-item>
        <el-sub-menu index="reports">
          <template #title>
            <el-icon><Document /></el-icon>
            <span>Report</span>
          </template>
          <el-menu-item index="/reports/fte-pioneer">
            <span>FTE Pioneer Report</span>
          </el-menu-item>
          <el-menu-item index="/reports/team-pioneer">
            <span>Team Pioneer Report</span>
          </el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>
    <el-main>
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { Message, User, Avatar, Folder, DataAnalysis, Document, UserFilled, MagicStick } from '@element-plus/icons-vue'
</script>

<style>
.app-container {
  height: 100vh;
}
.app-menu {
  height: 100%;
}
</style>