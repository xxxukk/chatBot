import axios from 'axios'

// 创建axios实例
const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
apiClient.interceptors.request.use(
  (config) => {
    console.log('发送请求:', config.method?.toUpperCase(), config.url)
    return config
  },
  (error) => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
apiClient.interceptors.response.use(
  (response) => {
    console.log('收到响应:', response.status, response.config.url)
    return response.data
  },
  (error) => {
    console.error('响应错误:', error)
    
    let errorMessage = '网络错误'
    
    if (error.response) {
      // 服务器返回错误状态码
      const { status, data } = error.response
      errorMessage = data?.detail || data?.message || `服务器错误 (${status})`
    } else if (error.request) {
      // 请求发送但没有收到响应
      errorMessage = '无法连接到服务器'
    } else {
      // 其他错误
      errorMessage = error.message || '未知错误'
    }
    
    return Promise.reject(new Error(errorMessage))
  }
)

// 健康检查API
export const healthApi = {
  check: () => apiClient.get('/api/health'),
  status: () => apiClient.get('/api/health/status')
}

// 聊天API
export const chatApi = {
  // 发送消息
  sendMessage: (data) => apiClient.post('/api/chat', data),
  
  // 获取对话列表
  getConversations: () => apiClient.get('/api/conversations'),
  
  // 获取对话历史
  getConversation: (conversationId) => 
    apiClient.get(`/api/conversations/${conversationId}`),
  
  // 删除对话
  deleteConversation: (conversationId) => 
    apiClient.delete(`/api/conversations/${conversationId}`)
}

// 摄像头相关API
export const cameraAPI = {
  // 初始化摄像头
  initialize: (cameraIndex = 0) => apiClient.post('/api/camera/init', {
    camera_index: cameraIndex
  }),
  
  // 获取摄像头状态
  getStatus: () => apiClient.get('/api/camera/status'),
  
  // 捕获图像
  capture: () => apiClient.post('/api/camera/capture', {}),
  
  // 释放摄像头
  release: () => apiClient.post('/api/camera/release', {}),
  
  // 获取可用摄像头列表
  getAvailable: () => apiClient.get('/api/camera/available')
}

// 多模态对话API
export const multimodalAPI = {
  // 多模态对话
  chat: (data) => apiClient.post('/api/chat/multimodal', data)
}

// 导出默认的API客户端
export default apiClient