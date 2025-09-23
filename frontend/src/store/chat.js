import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { chatApi } from '../services/api'

export const useChatStore = defineStore('chat', () => {
  // 状态
  const conversations = ref(new Map())
  const currentConversationId = ref(null)
  const isLoading = ref(false)
  const error = ref(null)

  // 计算属性
  const currentConversation = computed(() => {
    if (!currentConversationId.value) return null
    return conversations.value.get(currentConversationId.value)
  })

  const currentMessages = computed(() => {
    return currentConversation.value?.messages || []
  })

  // 方法
  const createNewConversation = () => {
    const conversationId = generateConversationId()
    const conversation = {
      id: conversationId,
      messages: [],
      createdAt: new Date(),
      updatedAt: new Date()
    }
    
    conversations.value.set(conversationId, conversation)
    currentConversationId.value = conversationId
    
    return conversationId
  }

  const setCurrentConversation = (conversationId) => {
    if (conversations.value.has(conversationId)) {
      currentConversationId.value = conversationId
    } else {
      // 如果对话不存在，创建新对话
      createNewConversation()
    }
  }

  const addMessage = (conversationId, message) => {
    const conversation = conversations.value.get(conversationId)
    if (conversation) {
      conversation.messages.push({
        ...message,
        id: generateMessageId(),
        timestamp: new Date()
      })
      conversation.updatedAt = new Date()
    }
  }

  const sendMessage = async (message, conversationId = null) => {
    try {
      isLoading.value = true
      error.value = null

      // 如果没有指定对话ID，使用当前对话或创建新对话
      const targetConversationId = conversationId || currentConversationId.value || createNewConversation()
      
      // 添加用户消息
      addMessage(targetConversationId, {
        role: 'user',
        content: message
      })

      // 调用API
      const response = await chatApi.sendMessage({
        message,
        conversation_id: targetConversationId
      })
      console.log("response-------------",response);

      // 添加AI回复
      addMessage(targetConversationId, {
        role: 'assistant',
        content: response.response_result,
        usage: response.usage
      })

      return response

    } catch (err) {
      error.value = err.message || '发送消息失败'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const loadConversation = async (conversationId) => {
    try {
      isLoading.value = true
      const conversation = await chatApi.getConversation(conversationId)
      
      // 转换消息格式
      const formattedMessages = conversation.messages.map(msg => ({
        id: generateMessageId(),
        role: msg.role,
        content: msg.content,
        timestamp: new Date(msg.timestamp)
      }))

      conversations.value.set(conversationId, {
        id: conversationId,
        messages: formattedMessages,
        createdAt: new Date(conversation.created_at),
        updatedAt: new Date(conversation.updated_at)
      })

      currentConversationId.value = conversationId

    } catch (err) {
      error.value = err.message || '加载对话失败'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const deleteConversation = async (conversationId) => {
    try {
      await chatApi.deleteConversation(conversationId)
      conversations.value.delete(conversationId)
      
      if (currentConversationId.value === conversationId) {
        currentConversationId.value = null
      }
      
    } catch (err) {
      error.value = err.message || '删除对话失败'
      throw err
    }
  }

  const setMessages = (conversationId, messages) => {
    const conversation = conversations.value.get(conversationId)
    if (conversation) {
      // 转换消息格式
      const formattedMessages = messages.map(msg => ({
        id: generateMessageId(),
        role: msg.role,
        content: msg.content,
        timestamp: new Date(msg.timestamp || Date.now())
      }))
      
      conversation.messages = formattedMessages
      conversation.updatedAt = new Date()
    }
  }

  const clearError = () => {
    error.value = null
  }

  // 工具函数
  const generateConversationId = () => {
    return 'conv_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9)
  }

  const generateMessageId = () => {
    return 'msg_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9)
  }

  return {
    // 状态
    conversations,
    currentConversationId,
    isLoading,
    error,
    
    // 计算属性
    currentConversation,
    currentMessages,
    
    // 方法
    createNewConversation,
    setCurrentConversation,
    addMessage,
    sendMessage,
    loadConversation,
    deleteConversation,
    setMessages,
    clearError
  }
})