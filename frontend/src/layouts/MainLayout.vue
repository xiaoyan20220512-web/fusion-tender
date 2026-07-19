<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Bell, DataAnalysis, MagicStick, Search } from '@element-plus/icons-vue'
import { isMockEnabled } from '@/api/http'

const route = useRoute()
const router = useRouter()
const activeMenu = computed(() => {
  if (route.path.startsWith('/subscriptions')) return '/subscriptions'
  if (route.path.includes('/results')) return '/results'
  if (route.path.startsWith('/executions')) return '/executions'
  return '/query'
})

function navigate(index: string) {
  if (index === '/query' || index === '/subscriptions') void router.push(index)
}
</script>

<template>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="brand" @click="router.push('/query')">
        <div class="brand-mark">TF</div>
        <div>
          <div class="brand-name">TenderFusion</div>
          <div class="brand-subtitle">智能招投标聚合</div>
        </div>
      </div>

      <div class="nav-caption">工作台</div>
      <el-menu
        :default-active="activeMenu"
        class="side-menu"
        background-color="transparent"
        text-color="#9aa9c4"
        active-text-color="#ffffff"
        @select="navigate"
      >
        <el-menu-item index="/query">
          <el-icon><Search /></el-icon>
          <span>智能查询</span>
        </el-menu-item>
        <el-menu-item index="/executions" disabled>
          <el-icon><DataAnalysis /></el-icon>
          <span>执行过程</span>
        </el-menu-item>
        <el-menu-item index="/results" disabled>
          <el-icon><MagicStick /></el-icon>
          <span>查询结果</span>
        </el-menu-item>
        <el-menu-item index="/subscriptions">
          <el-icon><Bell /></el-icon>
          <span>订阅管理</span>
        </el-menu-item>
      </el-menu>

      <div class="sidebar-footer">
        <div class="status-dot"></div>
        <div>
          <strong>{{ isMockEnabled ? '原型环境' : '服务已连接' }}</strong>
          <span>{{ isMockEnabled ? 'Mock API 已启用' : 'Live API 模式' }}</span>
        </div>
      </div>
    </aside>

    <main class="main-area">
      <div v-if="isMockEnabled" class="mock-banner">
        <span class="mock-badge">MOCK</span>
        当前为前端开发模式，页面中的公告、来源与统计均为演示数据，不代表真实抓取结果。
      </div>
      <RouterView />
    </main>
  </div>
</template>
