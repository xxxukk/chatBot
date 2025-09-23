<template>
  <div class="image-analysis">
    <el-card class="analysis-container" shadow="hover">
      <template #header>
        <div class="card-header">
          <h3>
            <el-icon><Picture /></el-icon>
            图像分析工具
          </h3>
        </div>
      </template>
      
      <!-- 图像上传区域 -->
      <div class="upload-section">
        <el-upload
          class="image-uploader"
          :show-file-list="false"
          :before-upload="beforeUpload"
          :on-change="handleImageChange"
          accept="image/*"
          drag
        >
          <div v-if="!imagePreview" class="upload-placeholder">
            <el-icon class="upload-icon"><Plus /></el-icon>
            <div class="upload-text">
              <p>点击或拖拽上传图像</p>
              <p class="upload-hint">支持 JPG、PNG、GIF 格式</p>
            </div>
          </div>
          <div v-else class="image-preview">
            <img :src="imagePreview" alt="预览图像" />
            <div class="image-overlay">
              <el-button type="danger" @click="clearImage" circle>
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
          </div>
        </el-upload>
      </div>
      
      <!-- 分析选项 -->
      <div class="analysis-options" v-if="imagePreview">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-button 
              type="primary" 
              @click="analyzeImage('basic')"
              :loading="isAnalyzing"
              block
            >
              <el-icon><View /></el-icon>
              基础分析
            </el-button>
          </el-col>
          <el-col :span="12">
            <el-button 
              type="success" 
              @click="analyzeImage('detailed')"
              :loading="isAnalyzing"
              block
            >
              <el-icon><Search /></el-icon>
              详细分析
            </el-button>
          </el-col>
        </el-row>
        
        <el-row :gutter="20" style="margin-top: 10px;">
          <el-col :span="12">
            <el-button 
              type="warning" 
              @click="extractFeatures"
              :loading="isAnalyzing"
              block
            >
              <el-icon><DataAnalysis /></el-icon>
              特征提取
            </el-button>
          </el-col>
          <el-col :span="12">
            <el-button 
              type="info" 
              @click="showCompareDialog = true"
              :disabled="!imagePreview"
              block
            >
              <el-icon><FullScreen /></el-icon>
              图像比较
            </el-button>
          </el-col>
        </el-row>
      </div>
      
      <!-- 分析结果 -->
      <div class="analysis-results" v-if="analysisResult">
        <el-divider>分析结果</el-divider>
        <el-card class="result-card">
          <div class="result-content" v-html="formatResult(analysisResult)"></div>
        </el-card>
      </div>
    </el-card>
    
    <!-- 图像比较对话框 -->
    <el-dialog
      v-model="showCompareDialog"
      title="图像比较"
      width="600px"
    >
      <div class="compare-section">
        <el-row :gutter="20">
          <el-col :span="12">
            <div class="compare-image">
              <h4>原图像</h4>
              <img v-if="imagePreview" :src="imagePreview" alt="原图像" />
            </div>
          </el-col>
          <el-col :span="12">
            <div class="compare-image">
              <h4>对比图像</h4>
              <el-upload
                :show-file-list="false"
                :before-upload="beforeUpload"
                :on-change="handleCompareImageChange"
                accept="image/*"
              >
                <div v-if="!compareImagePreview" class="upload-placeholder-small">
                  <el-icon><Plus /></el-icon>
                  <p>上传对比图像</p>
                </div>
                <img v-else :src="compareImagePreview" alt="对比图像" />
              </el-upload>
            </div>
          </el-col>
        </el-row>
      </div>
      
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showCompareDialog = false">取消</el-button>
          <el-button 
            type="primary" 
            @click="compareImages"
            :loading="isAnalyzing"
            :disabled="!compareImagePreview"
          >
            开始比较
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  Picture, 
  Plus, 
  Delete, 
  View, 
  Search, 
  DataAnalysis, 
  FullScreen 
} from '@element-plus/icons-vue'

export default {
  name: 'ImageAnalysis',
  components: {
    Picture,
    Plus,
    Delete,
    View,
    Search,
    DataAnalysis,
    FullScreen
  },
  setup() {
    const imagePreview = ref('')
    const imageBase64 = ref('')
    const compareImagePreview = ref('')
    const compareImageBase64 = ref('')
    const analysisResult = ref('')
    const isAnalyzing = ref(false)
    const showCompareDialog = ref(false)
    
    // 图像上传处理
    const beforeUpload = (file) => {
      const isImage = file.type.startsWith('image/')
      const isLt5M = file.size / 1024 / 1024 < 5
      
      if (!isImage) {
        ElMessage.error('只能上传图像文件!')
        return false
      }
      if (!isLt5M) {
        ElMessage.error('图像大小不能超过 5MB!')
        return false
      }
      return false // 阻止自动上传
    }
    
    const handleImageChange = (file) => {
      const reader = new FileReader()
      reader.onload = (e) => {
        imagePreview.value = e.target.result
        imageBase64.value = e.target.result.split(',')[1]
      }
      reader.readAsDataURL(file.raw)
    }
    
    const handleCompareImageChange = (file) => {
      const reader = new FileReader()
      reader.onload = (e) => {
        compareImagePreview.value = e.target.result
        compareImageBase64.value = e.target.result.split(',')[1]
      }
      reader.readAsDataURL(file.raw)
    }
    
    const clearImage = () => {
      imagePreview.value = ''
      imageBase64.value = ''
      analysisResult.value = ''
    }
    
    // 图像分析
    const analyzeImage = async (type) => {
      if (!imageBase64.value) {
        ElMessage.error('请先上传图像')
        return
      }
      
      isAnalyzing.value = true
      try {
        const endpoint = type === 'detailed' ? '/api/image/analyze/detailed' : '/api/image/analyze'
        const response = await fetch(endpoint, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            image_base64: imageBase64.value
          })
        })
        
        const result = await response.json()
        if (result.success) {
          analysisResult.value = result.data.analysis
          ElMessage.success('图像分析完成')
        } else {
          ElMessage.error(result.message || '分析失败')
        }
      } catch (error) {
        ElMessage.error('分析请求失败: ' + error.message)
      } finally {
        isAnalyzing.value = false
      }
    }
    
    // 特征提取
    const extractFeatures = async () => {
      if (!imageBase64.value) {
        ElMessage.error('请先上传图像')
        return
      }
      
      isAnalyzing.value = true
      try {
        const response = await fetch('/api/image/features', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            image_base64: imageBase64.value
          })
        })
        
        const result = await response.json()
        if (result.success) {
          analysisResult.value = `特征提取结果:\n${JSON.stringify(result.data.features, null, 2)}`
          ElMessage.success('特征提取完成')
        } else {
          ElMessage.error(result.message || '特征提取失败')
        }
      } catch (error) {
        ElMessage.error('特征提取请求失败: ' + error.message)
      } finally {
        isAnalyzing.value = false
      }
    }
    
    // 图像比较
    const compareImages = async () => {
      if (!imageBase64.value || !compareImageBase64.value) {
        ElMessage.error('请上传两张图像进行比较')
        return
      }
      
      isAnalyzing.value = true
      try {
        const response = await fetch('/api/image/compare', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            image1_base64: imageBase64.value,
            image2_base64: compareImageBase64.value
          })
        })
        
        const result = await response.json()
        if (result.success) {
          analysisResult.value = result.data.comparison
          showCompareDialog.value = false
          ElMessage.success('图像比较完成')
        } else {
          ElMessage.error(result.message || '比较失败')
        }
      } catch (error) {
        ElMessage.error('比较请求失败: ' + error.message)
      } finally {
        isAnalyzing.value = false
      }
    }
    
    // 格式化结果
    const formatResult = (result) => {
      return result.replace(/\n/g, '<br>')
    }
    
    return {
      imagePreview,
      compareImagePreview,
      analysisResult,
      isAnalyzing,
      showCompareDialog,
      beforeUpload,
      handleImageChange,
      handleCompareImageChange,
      clearImage,
      analyzeImage,
      extractFeatures,
      compareImages,
      formatResult
    }
  }
}
</script>

<style scoped>
.analysis-container {
  max-width: 800px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 10px;
}

.upload-section {
  margin-bottom: 20px;
}

.image-uploader {
  width: 100%;
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 300px;
  border: 2px dashed #d9d9d9;
  border-radius: 6px;
  cursor: pointer;
  transition: border-color 0.3s;
}

.upload-placeholder:hover {
  border-color: #409EFF;
}

.upload-icon {
  font-size: 48px;
  color: #c0c4cc;
  margin-bottom: 16px;
}

.upload-text p {
  margin: 4px 0;
  color: #606266;
}

.upload-hint {
  font-size: 12px;
  color: #909399;
}

.image-preview {
  position: relative;
  width: 100%;
  height: 300px;
  overflow: hidden;
  border-radius: 6px;
}

.image-preview img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.image-overlay {
  position: absolute;
  top: 10px;
  right: 10px;
}

.analysis-options {
  margin: 20px 0;
}

.analysis-results {
  margin-top: 20px;
}

.result-card {
  background-color: #f8f9fa;
}

.result-content {
  white-space: pre-wrap;
  line-height: 1.6;
}

.compare-section {
  margin: 20px 0;
}

.compare-image {
  text-align: center;
}

.compare-image h4 {
  margin-bottom: 10px;
  color: #606266;
}

.compare-image img {
  width: 100%;
  max-height: 200px;
  object-fit: contain;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
}

.upload-placeholder-small {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 200px;
  border: 2px dashed #d9d9d9;
  border-radius: 4px;
  cursor: pointer;
}

.upload-placeholder-small:hover {
  border-color: #409EFF;
}
</style>