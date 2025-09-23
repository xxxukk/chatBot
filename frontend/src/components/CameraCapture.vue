<template>
  <div class="camera-capture">
    <!-- 摄像头控制区域 -->
    <div class="camera-controls">
      <el-button 
        type="primary" 
        :icon="VideoCamera" 
        @click="initializeCamera"
        :loading="initializing"
        :disabled="cameraActive"
      >
        {{ cameraActive ? '摄像头已激活' : '启动摄像头' }}
      </el-button>
      
      <el-button 
        type="success" 
        :icon="Camera" 
        @click="captureImage"
        :disabled="!cameraActive"
        :loading="capturing"
      >
        拍照
      </el-button>
      
      <el-button 
        type="danger" 
        :icon="Close" 
        @click="releaseCamera"
        :disabled="!cameraActive"
      >
        关闭摄像头
      </el-button>
    </div>

    <!-- 摄像头状态显示 -->
    <div class="camera-status" v-if="cameraStatus">
      <el-tag :type="cameraActive ? 'success' : 'info'">
        状态: {{ cameraActive ? '已激活' : '未激活' }}
      </el-tag>
      <el-tag type="info" v-if="cameraStatus.resolution">
        分辨率: {{ cameraStatus.resolution }}
      </el-tag>
    </div>

    <!-- 图像预览区域 -->
    <div class="image-preview" v-if="capturedImage">
      <h4>捕获的图像:</h4>
      <div class="image-container">
        <img 
          :src="`data:image/jpeg;base64,${capturedImage}`" 
          alt="Captured Image"
          class="preview-image"
        />
        <div class="image-actions">
          <el-button 
            type="primary" 
            size="small" 
            @click="useCapturedImage"
          >
            使用此图像
          </el-button>
          <el-button 
            type="default" 
            size="small" 
            @click="clearImage"
          >
            清除
          </el-button>
        </div>
      </div>
    </div>

    <!-- 文件上传区域 -->
    <div class="file-upload">
      <el-upload
        class="upload-demo"
        drag
        :auto-upload="false"
        :show-file-list="false"
        accept="image/*"
        :on-change="handleFileChange"
      >
        <el-icon class="el-icon--upload"><upload-filled /></el-icon>
        <div class="el-upload__text">
          将图片拖到此处，或<em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            支持 jpg/png/gif 格式的图片文件
          </div>
        </template>
      </el-upload>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { VideoCamera, Camera, Close, UploadFilled } from '@element-plus/icons-vue'
import { cameraAPI } from '../services/api'

// 组件属性
const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  }
})

// 组件事件
const emit = defineEmits(['update:modelValue', 'imageSelected'])

// 响应式数据
const cameraActive = ref(false)
const cameraStatus = ref(null)
const capturedImage = ref('')
const initializing = ref(false)
const capturing = ref(false)

// 初始化摄像头
const initializeCamera = async () => {
  try {
    initializing.value = true
    const response = await cameraAPI.initialize()
    
    if (response.data.success) {
      cameraActive.value = true
      cameraStatus.value = response.data.data
      ElMessage.success('摄像头初始化成功')
    } else {
      ElMessage.error(response.data.message || '摄像头初始化失败')
    }
  } catch (error) {
    console.error('摄像头初始化错误:', error)
    ElMessage.error('摄像头初始化失败，请检查设备权限')
  } finally {
    initializing.value = false
  }
}

// 捕获图像
const captureImage = async () => {
  try {
    capturing.value = true
    const response = await cameraAPI.capture()
    
    if (response.data.success) {
      capturedImage.value = response.data.data.image_data
      ElMessage.success('图像捕获成功')
    } else {
      ElMessage.error(response.data.message || '图像捕获失败')
    }
  } catch (error) {
    console.error('图像捕获错误:', error)
    ElMessage.error('图像捕获失败')
  } finally {
    capturing.value = false
  }
}

// 释放摄像头
const releaseCamera = async () => {
  try {
    await cameraAPI.release()
    cameraActive.value = false
    cameraStatus.value = null
    ElMessage.success('摄像头已关闭')
  } catch (error) {
    console.error('释放摄像头错误:', error)
    ElMessage.error('关闭摄像头失败')
  }
}

// 使用捕获的图像
const useCapturedImage = () => {
  emit('update:modelValue', capturedImage.value)
  emit('imageSelected', capturedImage.value)
  ElMessage.success('图像已选择')
}

// 清除图像
const clearImage = () => {
  capturedImage.value = ''
  emit('update:modelValue', '')
}

// 处理文件上传
const handleFileChange = (file) => {
  const reader = new FileReader()
  reader.onload = (e) => {
    // 移除data URL前缀，只保留base64数据
    const base64Data = e.target.result.split(',')[1]
    capturedImage.value = base64Data
    emit('update:modelValue', base64Data)
    emit('imageSelected', base64Data)
    ElMessage.success('图片上传成功')
  }
  reader.readAsDataURL(file.raw)
}

// 获取摄像头状态
const getCameraStatus = async () => {
  try {
    const response = await cameraAPI.getStatus()
    if (response.data.success) {
      cameraStatus.value = response.data.data
      cameraActive.value = response.data.data.is_active
    }
  } catch (error) {
    console.error('获取摄像头状态错误:', error)
  }
}

// 组件挂载时获取状态
onMounted(() => {
  getCameraStatus()
})

// 组件卸载时释放摄像头
onUnmounted(() => {
  if (cameraActive.value) {
    releaseCamera()
  }
})
</script>

<style scoped>
.camera-capture {
  padding: 20px;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  background-color: #fafafa;
}

.camera-controls {
  display: flex;
  gap: 10px;
  margin-bottom: 15px;
  flex-wrap: wrap;
}

.camera-status {
  display: flex;
  gap: 10px;
  margin-bottom: 15px;
}

.image-preview {
  margin-bottom: 20px;
}

.image-preview h4 {
  margin-bottom: 10px;
  color: #303133;
}

.image-container {
  position: relative;
  display: inline-block;
}

.preview-image {
  max-width: 300px;
  max-height: 200px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.image-actions {
  margin-top: 10px;
  display: flex;
  gap: 10px;
}

.file-upload {
  margin-top: 20px;
}

.upload-demo {
  width: 100%;
}

.el-upload {
  width: 100%;
}

.el-upload-dragger {
  width: 100%;
}

@media (max-width: 768px) {
  .camera-controls {
    flex-direction: column;
  }
  
  .preview-image {
    max-width: 100%;
  }
}
</style>