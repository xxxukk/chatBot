<template>
  <div id="app">
    <el-container class="app-container">
      <el-header class="app-header">
        <div class="header-content">
          <h1 class="app-title">
            <el-icon><Camera /></el-icon>
            图像理解与多模态对话
          </h1>
          <div class="header-actions">
            <el-button type="primary" @click="newChat">
              <el-icon><Plus /></el-icon>
              新对话
            </el-button>
            <el-button type="info" @click="goToImageAnalysis">
              <el-icon><Picture /></el-icon>
              图像分析
            </el-button>
            <el-button type="success" @click="toggleCamera">
              <el-icon><VideoCamera /></el-icon>
              {{ cameraEnabled ? '关闭摄像头' : '开启摄像头' }}
            </el-button>
          </div>
        </div>
      </el-header>
      
      <el-main class="app-main">
        <router-view />
      </el-main>
    </el-container>
  </div>
</template>

<script>
import { Camera, Plus, VideoCamera, Picture } from '@element-plus/icons-vue'
import { useChatStore } from './store/chat'
import { useRouter } from 'vue-router'
import { ref } from 'vue'

export default {
  name: 'App',
  components: {
    Camera,
    Plus,
    VideoCamera,
    Picture
  },
  setup() {
    const chatStore = useChatStore()
    const router = useRouter()
    const cameraEnabled = ref(false)
    
    const newChat = () => {
      chatStore.createNewConversation()
      router.push('/')
    }
    
    const goToImageAnalysis = () => {
      router.push('/image-analysis')
    }
    
    const toggleCamera = async () => {
      try {
        const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
        
        if (cameraEnabled.value) {
          // 关闭摄像头
          await fetch(`${baseURL}/api/camera/release`, { 
            method: 'POST',
            headers: {
              'Content-Type': 'application/json'
            },
            body: JSON.stringify({})
          })
          cameraEnabled.value = false
        } else {
          // 开启摄像头
          const response = await fetch(`${baseURL}/api/camera/init`, { 
            method: 'POST',
            headers: {
              'Content-Type': 'application/json'
            },
            body: JSON.stringify({ camera_index: 0 })
          })
          if (response.ok) {
            cameraEnabled.value = true
          }
        }
      } catch (error) {
        console.error('摄像头操作失败:', error)
      }
    }
    
    return {
      newChat,
      goToImageAnalysis,
      toggleCamera,
      cameraEnabled
    }
  }
}
</script>

<style scoped>
.app-container {
  height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.app-header {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(0, 0, 0, 0.1);
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 100%;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.app-title {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 0;
  color: #2c3e50;
  font-size: 24px;
  font-weight: 600;
}

.app-main {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.header-actions {
  display: flex;
  gap: 10px;
}
</style>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', '微软雅黑', Arial, sans-serif;
}

#app {
  height: 100vh;
}
</style>