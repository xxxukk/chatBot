<template>
  <div class="conversation-history">
    <el-card class="history-card" shadow="hover">
      <template #header>
        <div class="card-header">
          <span>历史对话</span>
          <el-button 
            type="primary" 
            size="small" 
            @click="loadConversations"
            :loading="loading"
          >
            刷新
          </el-button>
        </div>
      </template>
      
      <div v-if="loading" class="loading-state">
        <el-skeleton :rows="3" animated />
      </div>
      
      <div v-else-if="conversations.length === 0" class="empty-state">
        <el-empty description="暂无历史对话" />
      </div>
      
      <div v-else class="conversations-list">
        <div
          v-for="conversation in conversations"
          :key="conversation.id"
          class="conversation-item"
          @click="selectConversation(conversation.id)"
        >
          <div class="conversation-info">
            <div class="conversation-title">
              对话 {{ conversation.id.substring(0, 8) }}...
            </div>
            <div class="conversation-meta">
              <span class="message-count">
                {{ conversation.message_count }} 条消息
              </span>
              <span class="created-time">
                {{ formatTime(conversation.created_at) }}
              </span>
            </div>
          </div>
          
          <div class="conversation-actions">
            <el-button
              type="danger"
              size="small"
              @click.stop="deleteConversation(conversation.id)"
              :loading="deletingIds.includes(conversation.id)"
            >
              删除
            </el-button>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { chatApi } from '../services/api'

// 组件事件
const emit = defineEmits(['conversationSelected'])

// 响应式数据
const conversations = ref([])
const loading = ref(false)
const deletingIds = ref([])

// 加载对话列表
const loadConversations = async () => {
  try {
    loading.value = true
    const response = await chatApi.getConversations()
    conversations.value = response.conversations || []
  } catch (error) {
    console.error('加载对话列表失败:', error)
    ElMessage.error('加载对话列表失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

// 选择对话
const selectConversation = (conversationId) => {
  emit('conversationSelected', conversationId)
}

// 删除对话
const deleteConversation = async (conversationId) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这个对话吗？此操作不可恢复。',
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )
    
    deletingIds.value.push(conversationId)
    
    await chatApi.deleteConversation(conversationId)
    
    // 从列表中移除
    conversations.value = conversations.value.filter(
      conv => conv.id !== conversationId
    )
    
    ElMessage.success('对话已删除')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除对话失败:', error)
      ElMessage.error('删除对话失败: ' + error.message)
    }
  } finally {
    deletingIds.value = deletingIds.value.filter(id => id !== conversationId)
  }
}

// 格式化时间
const formatTime = (timestamp) => {
  if (!timestamp) return ''
  
  const date = new Date(timestamp)
  const now = new Date()
  const diff = now - date
  
  // 小于1分钟
  if (diff < 60000) {
    return '刚刚'
  }
  
  // 小于1小时
  if (diff < 3600000) {
    return `${Math.floor(diff / 60000)}分钟前`
  }
  
  // 小于1天
  if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)}小时前`
  }
  
  // 大于1天
  return date.toLocaleDateString('zh-CN', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 组件挂载时加载数据
onMounted(() => {
  loadConversations()
})

// 暴露方法给父组件
defineExpose({
  loadConversations
})
</script>

<style scoped>
.conversation-history {
  height: 100%;
}

.history-card {
  height: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.loading-state {
  padding: 20px;
}

.empty-state {
  padding: 40px 20px;
  text-align: center;
}

.conversations-list {
  max-height: 500px;
  overflow-y: auto;
}

.conversation-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  border-bottom: 1px solid #f0f0f0;
  cursor: pointer;
  transition: background-color 0.2s;
}

.conversation-item:hover {
  background-color: #f5f7fa;
}

.conversation-item:last-child {
  border-bottom: none;
}

.conversation-info {
  flex: 1;
}

.conversation-title {
  font-weight: 500;
  color: #303133;
  margin-bottom: 4px;
}

.conversation-meta {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: #909399;
}

.conversation-actions {
  margin-left: 12px;
}

/* 滚动条样式 */
.conversations-list::-webkit-scrollbar {
  width: 6px;
}

.conversations-list::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.conversations-list::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.conversations-list::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}
</style>