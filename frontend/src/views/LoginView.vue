<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { userApi } from '@/api'

const router = useRouter()
const loginForm = ref({ username: '', password: '' })
const loading = ref(false)

const handleLogin = async () => {
  if (!loginForm.value.username || !loginForm.value.password) {
    ElMessage.warning('请输入用户名和密码')
    return
  }
  
  loading.value = true
  try {
    const response = await userApi.login(loginForm.value.username, loginForm.value.password)
    localStorage.setItem('access_token', response.access_token)
    ElMessage.success('登录成功')
    router.push('/layout')
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || '登录失败')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-container">
    <el-card class="login-card">
      <template #header><div class="card-header"><h2>企业知识图谱管理系统</h2></div></template>
      <el-form :model="loginForm" @submit.prevent="handleLogin">
        <el-form-item><el-input v-model="loginForm.username" placeholder="用户名" prefix-icon="User" size="large" /></el-form-item>
        <el-form-item><el-input v-model="loginForm.password" type="password" placeholder="密码" prefix-icon="Lock" size="large" show-password @keyup.enter="handleLogin" /></el-form-item>
        <el-form-item><el-button type="primary" size="large" :loading="loading" style="width: 100%" @click="handleLogin">登录</el-button></el-form-item>
      </el-form>
      <div class="footer"><span>还没有账号？</span><router-link to="/register">立即注册</router-link></div>
    </el-card>
  </div>
</template>

<style scoped>
.login-container { display: flex; justify-content: center; align-items: center; min-height: 100vh; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
.login-card { width: 400px; }
.card-header h2 { text-align: center; margin: 0; color: #333; }
.footer { text-align: center; margin-top: 16px; }
.footer a { color: #409eff; text-decoration: none; margin-left: 8px; }
</style>