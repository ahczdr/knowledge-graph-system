<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { userApi } from '@/api'

const router = useRouter()
const route = useRoute()
const username = ref('')

const menuItems = [
  { path: '/layout/dashboard', title: '首页', icon: 'House' },
  { path: '/layout/documents', title: '文档管理', icon: 'Document' },
  { path: '/layout/knowledge-graph', title: '知识图谱', icon: 'Connection' },
  { path: '/layout/qa', title: '智能问答', icon: 'ChatDotRound' }
]

const handleMenuSelect = (path: string) => router.push(path)

const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '提示', { type: 'warning' })
    localStorage.removeItem('access_token')
    ElMessageBox.success('已退出登录')
    router.push('/login')
  } catch {}
}

const getUserInfo = async () => {
  try {
    const user = await userApi.getCurrentUser()
    username.value = user.username
  } catch { router.push('/login') }
}

onMounted(() => { getUserInfo() })
</script>

<template>
  <el-container class="layout-container">
    <el-aside width="220px" style="background-color: #304156;">
      <div class="logo"><h3>知识图谱</h3></div>
      <el-menu :default-active="route.path" @select="handleMenuSelect" style="background-color: #304156; border-right: none;">
        <el-menu-item v-for="item in menuItems" :key="item.path" :index="item.path">
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.title }}</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header style="background: #fff; box-shadow: 0 1px 4px rgba(0,21,41,.08); display: flex; align-items: center; justify-content: flex-end; padding: 0 20px;">
        <div style="display: flex; align-items: center; gap: 16px;">
          <span>欢迎, {{ username }}</span>
          <el-button type="danger" size="small" @click="handleLogout">退出</el-button>
        </div>
      </el-header>
      <el-main style="background-color: #f0f2f5; padding: 20px;"><router-view /></el-main>
    </el-container>
  </el-container>
</template>

<style scoped>
.layout-container { height: 100vh; }
.logo { height: 60px; display: flex; align-items: center; justify-content: center; background-color: #263445; }
.logo h3 { color: #fff; margin: 0; }
.el-menu-item { color: #bfcbd9; }
.el-menu-item:hover, .el-menu-item.is-active { background-color: #263445; color: #409eff; }
</style>