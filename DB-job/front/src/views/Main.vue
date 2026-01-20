<template>
  <div class="main-container">
    <!-- 顶部导航栏 -->
    <header class="main-header">
      <div class="header-left">
        <div class="logo">
          <i class="el-icon-s-platform"></i>
          <span>AIGC检测系统</span>
        </div>
      </div>

      <div class="header-right">
        <el-dropdown @command="handleCommand">
          <div class="user-profile">
            <el-avatar :size="36" :src="userAvatar" class="user-avatar">
              {{ user_name?.charAt(0) }}
            </el-avatar>
            <span class="user-name">{{ user_name }}</span>
            <i class="el-icon-arrow-down"></i>
          </div>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">
                <i class="el-icon-user"></i>个人资料
              </el-dropdown-item>
              <el-dropdown-item command="history">
                <i class="el-icon-document"></i>检测记录
              </el-dropdown-item>
              <el-dropdown-item divided command="logout">
                <i class="el-icon-switch-button"></i>退出登录
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </header>

    <!-- 主要内容区 -->
    <main class="main-content">
      <!-- 检测模式切换 -->
      <div class="detection-mode">
        <h2 class="section-title">选择检测模式</h2>
        <div class="mode-cards">
          <div
            class="mode-card"
            :class="{ 'active': selectedDetection === 'text' }"
            @click="selectedDetection = 'text'"
          >
            <div class="mode-icon text">
              <i class="el-icon-document"></i>
            </div>
            <h3>文本检测</h3>
            <p>检测文本是否为AI生成</p>
          </div>

          <div
            class="mode-card"
            :class="{ 'active': selectedDetection === 'image' }"
            @click="selectedDetection = 'image'"
          >
            <div class="mode-icon image">
              <i class="el-icon-picture"></i>
            </div>
            <h3>图像检测</h3>
            <p>检测图像是否为AI生成</p>
          </div>

          <div
            class="mode-card"
            :class="{ 'active': selectedDetection === 'audio' }"
            @click="selectedDetection = 'audio'"
          >
            <div class="mode-icon audio">
              <i class="el-icon-microphone"></i>
            </div>
            <h3>音频检测</h3>
            <p>检测音频是否为AI生成</p>
          </div>
        </div>
      </div>

      <!-- 文件上传区域 -->
      <div class="upload-section">
        <div class="upload-header">
          <h2 class="section-title">{{ modeTitle }}文件上传</h2>
          <div class="upload-actions">
            <el-button
              type="primary"
              @click="refreshFiles"
              icon="el-icon-refresh"
              size="small"
              circle
            />
            <el-button
              type="success"
              @click="goToHistoryPage"
              icon="el-icon-tickets"
              size="small"
            >
              查看记录
            </el-button>
          </div>
        </div>

        <!-- 上传区域 -->
        <div
          class="upload-area"
          @dragover.prevent="dragOver = true"
          @dragleave="dragOver = false"
          @drop="handleDrop"
          :class="{ 'drag-over': dragOver }"
        >
          <input
            type="file"
            :id="`file-upload-${selectedDetection}`"
            :accept="fileAccept"
            multiple
            @change="handleFileUpload"
            class="upload-input"
          />

          <div class="upload-content">
            <i class="el-icon-upload upload-icon"></i>
            <h3>拖放文件到此处或点击上传</h3>
            <p class="upload-hint">支持 {{ fileHint }}</p>
            <el-button
              type="primary"
              @click="triggerFileInput"
              size="large"
              class="upload-btn"
            >
              选择文件
            </el-button>
          </div>
        </div>

        <!-- 文件预览区域 -->
        <div v-if="currentFiles.length > 0" class="files-preview">
          <h3>已选择文件 ({{ currentFiles.length }})</h3>
          <div class="files-grid">
            <div
              v-for="(file, index) in currentFiles"
              :key="file.id"
              class="file-card"
            >
              <div class="file-preview">
                <div v-if="selectedDetection === 'text'" class="text-preview">
                  <i class="el-icon-document"></i>
                </div>
                <div v-if="selectedDetection === 'image'" class="image-preview">
                  <img :src="file.url" :alt="file.name" />
                </div>
                <div v-if="selectedDetection === 'audio'" class="audio-preview">
                  <i class="el-icon-headset"></i>
                </div>
              </div>

              <div class="file-info">
                <h4 class="file-name">{{ file.name }}</h4>
                <p class="file-size">{{ formatFileSize(file.size) }}</p>
                <div class="file-actions">
                  <el-button
                    type="primary"
                    size="small"
                    @click="submitFile(index)"
                    :loading="file.isSubmitted"
                    :disabled="file.isSubmitted"
                  >
                    {{ file.isSubmitted ? '已提交' : '提交检测' }}
                  </el-button>
                  <el-button
                    type="danger"
                    size="small"
                    icon="el-icon-delete"
                    @click="deleteFile(index)"
                    circle
                  />
                </div>

                <!-- 检测结果 -->
                <div v-if="file.result" class="file-result">
                  <el-tag
                    :type="file.result === '提交完毕！' ? 'success' : 'danger'"
                    size="small"
                  >
                    {{ file.result }}
                  </el-tag>
                </div>
              </div>
            </div>
          </div>

          <!-- 批量操作 -->
          <div class="batch-actions">
            <el-button
              type="primary"
              @click="submitAllFiles"
              :disabled="currentFiles.length === 0"
              size="large"
            >
              批量提交所有文件
            </el-button>
            <el-button
              @click="clearAllFiles"
              :disabled="currentFiles.length === 0"
              size="large"
            >
              清空所有文件
            </el-button>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const router = useRouter()
const dragOver = ref(false)

// 用户信息
const user_name = localStorage.getItem('user_name')
const userAvatar = ref('')

// 检测模式
const selectedDetection = ref('text')

// 文件相关
const textFiles = ref([])
const imageFiles = ref([])
const audioFiles = ref([])

const currentFiles = computed(() => {
  switch (selectedDetection.value) {
    case 'text': return textFiles.value
    case 'image': return imageFiles.value
    case 'audio': return audioFiles.value
    default: return []
  }
})

const modeTitle = computed(() => {
  const titles = {
    text: '文本',
    image: '图像',
    audio: '音频'
  }
  return titles[selectedDetection.value]
})

const fileAccept = computed(() => {
  const accepts = {
    text: '.txt,.md,.doc,.docx,.pdf',
    image: 'image/*',
    audio: 'audio/*'
  }
  return accepts[selectedDetection.value]
})

const fileHint = computed(() => {
  const hints = {
    text: 'txt, md, doc, docx, pdf 格式',
    image: 'jpg, png, gif, webp 等图片格式',
    audio: 'mp3, wav, ogg, m4a 等音频格式'
  }
  return hints[selectedDetection.value]
})

// 方法
const triggerFileInput = () => {
  document.getElementById(`file-upload-${selectedDetection.value}`).click()
}

const handleFileUpload = (event) => {
  const files = Array.from(event.target.files)
  const currentType = selectedDetection.value

  files.forEach(file => {
    const isDuplicate = currentFiles.value.some(f => f.name === file.name)
    if (!isDuplicate) {
      const uniqueId = Date.now() + Math.random().toString(36).substring(2)

      const fileData = {
        id: uniqueId,
        name: file.name,
        file: file,
        size: file.size,
        isSubmitted: false,
        result: null
      }

      if (currentType === 'text') {
        fileData.content = ''
        const reader = new FileReader()
        reader.onload = () => {
          fileData.content = reader.result
        }
        reader.readAsText(file)
      } else {
        fileData.url = URL.createObjectURL(file)
      }

      switch (currentType) {
        case 'text': textFiles.value.push(fileData); break
        case 'image': imageFiles.value.push(fileData); break
        case 'audio': audioFiles.value.push(fileData); break
      }
    } else {
      ElMessage.warning(`文件 "${file.name}" 已存在`)
    }
  })
}

const handleDrop = (event) => {
  event.preventDefault()
  dragOver.value = false

  const files = Array.from(event.dataTransfer.files)
  const input = document.getElementById(`file-upload-${selectedDetection.value}`)
  input.files = event.dataTransfer.files
  handleFileUpload({ target: input })
}

const submitFile = async (index) => {
  const file = currentFiles.value[index]
  file.isSubmitted = true

  const formData = new FormData()
  formData.append('content_type', selectedDetection.value.charAt(0).toUpperCase() + selectedDetection.value.slice(1))
  formData.append('content_data', file.file)

  try {
    const response = await axios.post('http://10.180.85.112:5000/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
        'Authorization': `Bearer ${localStorage.getItem('access_token')}`
      }
    })

    if (response.data.success) {
      file.result = "提交完毕！"
      ElMessage.success('提交成功！请到历史记录中查看检测结果。')
    } else {
      file.result = '提交失败'
    }
  } catch (error) {
    console.error('提交失败', error)
    file.result = '提交失败'
  }
}

const submitAllFiles = () => {
  currentFiles.value.forEach((_, index) => {
    if (!currentFiles.value[index].isSubmitted) {
      submitFile(index)
    }
  })
}

const deleteFile = (index) => {
  const file = currentFiles.value[index]
  if (file.url) {
    URL.revokeObjectURL(file.url)
  }

  switch (selectedDetection.value) {
    case 'text': textFiles.value.splice(index, 1); break
    case 'image': imageFiles.value.splice(index, 1); break
    case 'audio': audioFiles.value.splice(index, 1); break
  }
}

const clearAllFiles = () => {
  currentFiles.value.forEach(file => {
    if (file.url) {
      URL.revokeObjectURL(file.url)
    }
  })

  switch (selectedDetection.value) {
    case 'text': textFiles.value = []; break
    case 'image': imageFiles.value = []; break
    case 'audio': audioFiles.value = []; break
  }
}

const refreshFiles = () => {
  clearAllFiles()
  ElMessage.info('已刷新文件列表')
}

const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

const goToHistoryPage = () => {
  router.push('/history')
}

const handleCommand = (command) => {
  switch (command) {
    case 'logout':
      localStorage.clear()
      router.push('/login')
      break
    case 'history':
      goToHistoryPage()
      break
    case 'profile':
      ElMessage.info('个人资料功能开发中')
      break
  }
}

// 清理对象URL
watch(() => selectedDetection.value, () => {
  dragOver.value = false
})
</script>

<style scoped>
.main-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}

.main-header {
  background: white;
  padding: 0 30px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 2px 20px rgba(0, 0, 0, 0.08);
  position: sticky;
  top: 0;
  z-index: 1000;
}

.header-left .logo {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 20px;
  font-weight: 600;
  color: #333;
}

.header-left .logo i {
  font-size: 28px;
  color: #667eea;
}

.user-profile {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 16px;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.user-profile:hover {
  background: #f5f7fa;
}

.user-avatar {
  background: linear-gradient(135deg, #667eea, #764ba2);
}

.user-name {
  font-weight: 500;
  color: #333;
}

.main-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 30px;
}

.section-title {
  font-size: 24px;
  font-weight: 600;
  color: #333;
  margin-bottom: 20px;
}

.detection-mode {
  margin-bottom: 40px;
}

.mode-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.mode-card {
  background: white;
  border-radius: 16px;
  padding: 30px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 2px solid transparent;
}

.mode-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.mode-card.active {
  border-color: #667eea;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1), rgba(118, 75, 162, 0.1));
}

.mode-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto 20px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 36px;
}

.mode-icon.text {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
  color: white;
}

.mode-icon.image {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
  color: white;
}

.mode-icon.audio {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
  color: white;
}

.mode-card h3 {
  font-size: 20px;
  font-weight: 600;
  color: #333;
  margin-bottom: 10px;
}

.mode-card p {
  color: #666;
  font-size: 14px;
}

.upload-section {
  background: white;
  border-radius: 20px;
  padding: 30px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.08);
}

.upload-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.upload-actions {
  display: flex;
  gap: 10px;
}

.upload-area {
  border: 2px dashed #d9d9d9;
  border-radius: 16px;
  padding: 60px 20px;
  text-align: center;
  margin-bottom: 30px;
  transition: all 0.3s ease;
  position: relative;
}

.upload-area.drag-over {
  border-color: #667eea;
  background: rgba(102, 126, 234, 0.05);
}

.upload-input {
  position: absolute;
  width: 100%;
  height: 100%;
  top: 0;
  left: 0;
  opacity: 0;
  cursor: pointer;
}

.upload-content {
  pointer-events: none;
}

.upload-icon {
  font-size: 60px;
  color: #667eea;
  margin-bottom: 20px;
}

.upload-area h3 {
  font-size: 20px;
  color: #333;
  margin-bottom: 10px;
}

.upload-hint {
  color: #999;
  margin-bottom: 30px;
}

.upload-btn {
  min-width: 160px;
}

.files-preview h3 {
  font-size: 18px;
  margin-bottom: 20px;
  color: #333;
}

.files-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.file-card {
  background: #f8f9fa;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  gap: 15px;
  transition: all 0.3s ease;
}

.file-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
}

.file-preview {
  flex-shrink: 0;
  width: 80px;
  height: 80px;
  border-radius: 8px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
}

.text-preview {
  background: #4facfe;
  color: white;
  font-size: 32px;
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.image-preview img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.audio-preview {
  background: #fa709a;
  color: white;
  font-size: 32px;
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.file-info {
  flex: 1;
}

.file-name {
  font-weight: 500;
  margin-bottom: 5px;
  color: #333;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.file-size {
  color: #666;
  font-size: 12px;
  margin-bottom: 10px;
}

.file-actions {
  display: flex;
  gap: 8px;
  margin-bottom: 10px;
}

.file-result {
  margin-top: 5px;
}

.batch-actions {
  display: flex;
  gap: 20px;
  justify-content: center;
  padding-top: 20px;
  border-top: 1px solid #eee;
}
</style>