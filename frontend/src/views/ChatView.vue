<template>
  <div class="chat-view">
    <div class="chat-layout">
      <!-- 历史对话侧边栏 -->
      <div class="sidebar" v-if="showHistory">
        <ConversationHistory @conversationSelected="loadConversation" />
      </div>
      
      <!-- 主聊天区域 -->
      <div class="main-chat">
        <el-card class="chat-container" shadow="hover">
      <!-- 消息列表区域 -->
      <div class="messages-container" ref="messagesContainer">
        <div v-if="messages.length === 0" class="empty-state">
          <el-icon class="empty-icon"><ChatDotRound /></el-icon>
          <h3>开始新的对话</h3>
          <p>向AI助手提问任何问题，我会尽力帮助您！</p>
        </div>
        
        <div v-else class="messages-list">
          <div
            v-for="message in messages"
            :key="message.id"
            :class="['message-item', `message-${message.role}`]"
          >
            <div class="message-avatar">
              <el-avatar
                :size="40"
                :src="message.role === 'user' ? null : null"
                :icon="message.role === 'user' ? UserFilled : Avatar"
                :style="{ 
                  backgroundColor: message.role === 'user' ? '#409EFF' : '#67C23A' 
                }"
              />
            </div>
            
            <div class="message-content">
              <div class="message-header">
                <span class="message-role">
                  {{ message.role === 'user' ? '您' : 'AI助手' }}
                </span>
                <span class="message-time">
                  {{ formatTime(message.timestamp) }}
                </span>
              </div>
              
              <div class="message-text" v-html="formatMessage(message.content)"></div>
              
              <div class="message-image" v-if="message.has_image">
                <el-tag size="small" type="success">包含图像</el-tag>
              </div>
              
              <div v-if="message.usage" class="message-usage">
                <el-tag size="small" type="info">
                  Token使用: {{ message.usage.total_tokens }}
                </el-tag>
              </div>
            </div>
          </div>
        </div>
      </div>
      
      <!-- 摄像头组件 -->
      <div class="camera-section" v-if="showCamera">
        <CameraCapture 
          v-model="selectedImage"
          @imageSelected="onImageSelected"
        />
      </div>
      
      <!-- 输入区域 -->
      <div class="input-container">
        <!-- 工具栏 -->
        <div class="toolbar">
          <el-button 
            :type="showCamera ? 'primary' : 'default'"
            :icon="Camera"
            size="small"
            @click="toggleCamera"
          >
            {{ showCamera ? '隐藏摄像头' : '使用摄像头' }}
          </el-button>
          
          <el-button 
            type="success"
            :icon="VideoCamera"
            size="small"
            @click="captureAndSend"
            :disabled="!selectedImage && !showCamera"
          >
            拍照并发送
          </el-button>
          
          <el-tag v-if="selectedImage" type="success" size="small">
            已选择图像
          </el-tag>
        </div>
        
        <el-form @submit.prevent="handleSendMessage">
          <el-input
            v-model="inputMessage"
            type="textarea"
            :rows="3"
            placeholder="输入您的问题..."
            :disabled="isLoading"
            @keydown.ctrl.enter="handleSendMessage"
            class="message-input"
          />
          
          <div class="input-actions">
            <div class="input-tips">
              <el-text size="small" type="info">
                按 Ctrl + Enter 发送消息
              </el-text>
            </div>
            
            <div class="action-buttons">
              <el-button
                v-if="messages.length > 0"
                @click="clearConversation"
                :disabled="isLoading"
              >
                <el-icon><Delete /></el-icon>
                清空对话
              </el-button>
              
              <el-button
                type="primary"
                @click="handleSendMessage"
                :loading="isLoading"
                :disabled="!inputMessage.trim() && !selectedImage"
              >
                <el-icon><Promotion /></el-icon>
                发送消息
              </el-button>
            </div>
          </div>
        </el-form>
      </div>
        </el-card>
      </div>
      
      <!-- 历史对话切换按钮 -->
      <div class="history-toggle">
        <el-button 
          type="primary" 
          circle 
          @click="toggleHistory"
          :icon="showHistory ? 'ArrowLeft' : 'ArrowRight'"
        />
      </div>
    </div>
    
    <!-- 错误提示 -->
    <el-alert
      v-if="error"
      :title="error"
      type="error"
      show-icon
      closable
      @close="clearError"
      class="error-alert"
    />
  </div>
</template>

<script>
import { ref, computed, nextTick, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useChatStore } from '../store/chat'
import { 
  ChatDotRound, 
  UserFilled, 
  Avatar, 
  Promotion, 
  Delete,
  Camera,
  VideoCamera,
  ArrowLeft,
  ArrowRight
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { multimodalAPI, chatApi } from '../services/api'
import CameraCapture from '../components/CameraCapture.vue'
import ConversationHistory from '../components/ConversationHistory.vue'

export default {
  name: 'ChatView',
  components: {
    CameraCapture,
    ConversationHistory,
    ChatDotRound,
    UserFilled,
    Avatar,
    Promotion,
    Delete,
    ArrowLeft,
    ArrowRight
  },
  props: {
    conversationId: String
  },
  setup(props) {
    const route = useRoute()
    const chatStore = useChatStore()
    
    const inputMessage = ref('')
    const messagesContainer = ref(null)
    
    // 多模态相关数据
    const showCamera = ref(false)
    const selectedImage = ref('')
    
    // 历史对话相关数据
    const showHistory = ref(false)
    const currentConversationId = ref(null)
    
    // 计算属性
    const messages = computed(() => chatStore.currentMessages)
    const isLoading = computed(() => chatStore.isLoading)
    const error = computed(() => chatStore.error)
    
    // 方法
    const handleSendMessage = async () => {
      if ((!inputMessage.value.trim() && !selectedImage.value) || isLoading.value) {
        return
      }

      const messageText = inputMessage.value.trim()
      const conversationId = route.params.conversationId || chatStore.currentConversationId

      try {
        
        if (selectedImage.value) {
          // 添加用户消息到对话中
          if (conversationId) {
            chatStore.addMessage(conversationId, {
              role: 'user',
              content: messageText || '请分析这张图片',
              has_image: true
            })
          }
          
          // 发送多模态消息
          const response = await multimodalAPI.chat({
            text: messageText || '请分析这张图片',
            image_data: selectedImage.value,
            conversation_id: conversationId,
            use_camera: false
          })
          
          // 添加AI回复到对话中
          if (conversationId && response.response) {
            chatStore.addMessage(conversationId, {
              role: 'assistant',
              content: response.response,
              usage: response.usage
            })
          }
          
        } else {
          // 发送普通文本消息
          console.log("发送普通文本");
          
          await chatStore.sendMessage(messageText, conversationId)
        }
        
        // 清空输入
        inputMessage.value = ''
        selectedImage.value = ''
        
        // 滚动到底部
        await scrollToBottom()
        ElMessage.success('消息发送成功')
        
      } catch (err) {
        console.error('发送消息失败:', err)
        ElMessage.error(err.message || '发送消息失败')
      }
    }
    
    // 切换摄像头显示
    const toggleCamera = () => {
      showCamera.value = !showCamera.value
      if (!showCamera.value) {
        selectedImage.value = ''
      }
    }
    
    // 图像选择回调
    const onImageSelected = (imageData) => {
      selectedImage.value = imageData
      ElMessage.success('图像已选择，可以发送消息了')
    }
    
    // 拍照并发送
    const captureAndSend = async () => {
      if (!selectedImage.value) {
        ElMessage.warning('请先拍照或选择图像')
        return
      }
      
      const conversationId = route.params.conversationId || chatStore.currentConversationId
      const messageText = inputMessage.value.trim() || '请分析这张图片'
      
      try {
        
        // 添加用户消息到对话中
        if (conversationId) {
          chatStore.addMessage(conversationId, {
            role: 'user',
            content: messageText,
            has_image: true
          })
        }
        
        const response = await multimodalAPI.chat({
          text: messageText,
          image_data: selectedImage.value,
          conversation_id: conversationId,
          use_camera: false
        })
        
        // 添加AI回复到对话中
        if (conversationId && response.response) {
          chatStore.addMessage(conversationId, {
            role: 'assistant',
            content: response.response,
            usage: response.usage
          })
        }
        
        // 清空输入
        inputMessage.value = ''
        selectedImage.value = ''
        
        // 滚动到底部
        await scrollToBottom()
        
        ElMessage.success('多模态消息发送成功')
        
      } catch (error) {
        console.error('发送多模态消息失败:', error)
        ElMessage.error('发送失败，请重试')
      }
    }
    
    const clearConversation = () => {
      chatStore.createNewConversation()
      ElMessage.success('对话已清空')
    }
    
    const clearError = () => {
      chatStore.clearError()
    }
    
    const scrollToBottom = async () => {
      await nextTick()
      if (messagesContainer.value) {
        messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
      }
    }
    
    const formatTime = (timestamp) => {
      if (!timestamp) return ''
      const date = new Date(timestamp)
      return date.toLocaleTimeString('zh-CN', {
        hour: '2-digit',
        minute: '2-digit'
      })
    }
    
    const formatMessage = (content) => {
      if (!content) return ''
      // 简单的换行处理
      return content.replace(/\n/g, '<br>')
    }
    
    // 历史对话相关方法
    const toggleHistory = () => {
      showHistory.value = !showHistory.value
    }
    
    const loadConversation = async (conversationId) => {
      try {
        const response = await chatApi.getConversation(conversationId)
        currentConversationId.value = conversationId
        
        // 更新聊天存储中的消息
        chatStore.setMessages(conversationId, response.messages || [])
        chatStore.setCurrentConversation(conversationId)
        
        ElMessage.success('历史对话加载成功')
        
        // 滚动到底部
        await scrollToBottom()
      } catch (error) {
        console.error('加载对话失败:', error)
        ElMessage.error('加载对话失败: ' + error.message)
      }
    }
    
    // 监听消息变化，自动滚动到底部
    watch(messages, () => {
      scrollToBottom()
    }, { deep: true })
    
    // 监听路由参数变化
    watch(() => route.params.conversationId, (newId) => {
      if (newId) {
        chatStore.setCurrentConversation(newId)
      } else if (!chatStore.currentConversationId) {
        chatStore.createNewConversation()
      }
    }, { immediate: true })
    
    onMounted(() => {
      // 如果没有当前对话，创建新对话
      if (!chatStore.currentConversationId) {
        chatStore.createNewConversation()
      }
    })
    
    return {
      inputMessage,
      messagesContainer,
      messages,
      isLoading,
      error,
      handleSendMessage,
      clearConversation,
      clearError,
      formatTime,
      formatMessage,
      showCamera,
      selectedImage,
      toggleCamera,
      onImageSelected,
      captureAndSend,
      showHistory,
      toggleHistory,
      loadConversation
    }
  }
}
</script>

<style scoped>
.chat-view {
  height: calc(100vh - 120px);
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.chat-layout {
  display: flex;
  height: 100%;
  position: relative;
}

.sidebar {
  width: 300px;
  margin-right: 20px;
  transition: all 0.3s ease;
}

.main-chat {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.history-toggle {
  position: absolute;
  right: -20px;
  top: 50%;
  transform: translateY(-50%);
  z-index: 10;
}

.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100%;
}

.chat-container :deep(.el-card__body) {
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: 0;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #fafafa;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #909399;
  text-align: center;
}

.empty-icon {
  font-size: 64px;
  margin-bottom: 20px;
  color: #c0c4cc;
}

.messages-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.message-item {
  display: flex;
  gap: 12px;
  animation: fadeInUp 0.3s ease-out;
}

.message-user {
  flex-direction: row-reverse;
}

.message-avatar {
  flex-shrink: 0;
}

.message-content {
  flex: 1;
  max-width: 70%;
}

.message-user .message-content {
  text-align: right;
}

.message-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  font-size: 12px;
  color: #909399;
}

.message-user .message-header {
  flex-direction: row-reverse;
}

.message-role {
  font-weight: 600;
}

.message-text {
  background: white;
  padding: 12px 16px;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  line-height: 1.6;
  word-wrap: break-word;
}

.message-user .message-text {
  background: #409EFF;
  color: white;
}

.message-usage {
  margin-top: 8px;
}

.message-user .message-usage {
  text-align: right;
}

.input-container {
  border-top: 1px solid #ebeef5;
  padding: 20px;
  background: white;
}

.message-input {
  margin-bottom: 12px;
}

.input-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.action-buttons {
  display: flex;
  gap: 12px;
}

.error-alert {
  margin-top: 20px;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

/* 滚动条样式 */
.messages-container::-webkit-scrollbar {
  width: 6px;
}

.messages-container::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.messages-container::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.messages-container::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

.camera-section {
  margin-bottom: 20px;
  border-top: 1px solid #e4e7ed;
  padding-top: 20px;
}

.toolbar {
  display: flex;
  gap: 10px;
  margin-bottom: 10px;
  flex-wrap: wrap;
  align-items: center;
}

.message-image {
  margin-top: 5px;
}
</style>