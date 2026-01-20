<template>
  <div class="history-container">
    <!-- 顶部导航 -->
    <header class="history-header">
      <div class="header-content">
        <el-button
          @click="goToDetectionPage"
          type="primary"
          icon="el-icon-arrow-left"
          class="back-btn"
        >
          返回检测
        </el-button>

        <div class="header-title">
          <h1>检测历史记录</h1>
          <p>查看所有检测结果和统计数据</p>
        </div>
      </div>

      <div class="header-stats">
        <div class="stat-card">
          <div class="stat-icon total">
            <i class="el-icon-tickets"></i>
          </div>
          <div class="stat-info">
            <h3>{{ totalItems }}</h3>
            <p>总检测数</p>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon text">
            <i class="el-icon-document"></i>
          </div>
          <div class="stat-info">
            <h3>{{ dataTypeCounts.Text || 0 }}</h3>
            <p>文本检测</p>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon image">
            <i class="el-icon-picture"></i>
          </div>
          <div class="stat-info">
            <h3>{{ dataTypeCounts.Image || 0 }}</h3>
            <p>图像检测</p>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon audio">
            <i class="el-icon-microphone"></i>
          </div>
          <div class="stat-info">
            <h3>{{ dataTypeCounts.Audio || 0 }}</h3>
            <p>音频检测</p>
          </div>
        </div>
      </div>
    </header>

    <!-- 主要内容区 -->
    <main class="history-content">
      <!-- 操作栏 -->
      <div class="action-bar">
        <div class="action-left">
          <el-input
            v-model="searchQuery"
            placeholder="搜索内容类型、检测结果..."
            prefix-icon="el-icon-search"
            clearable
            @clear="clearSearch"
            class="search-input"
          />

          <el-select
            v-model="statusFilter"
            placeholder="状态筛选"
            clearable
            class="filter-select"
          >
            <el-option label="全部" value="" />
            <el-option label="待处理" value="Pending" />
            <el-option label="处理中" value="Processing" />
            <el-option label="已完成" value="Completed" />
            <el-option label="错误" value="Error" />
          </el-select>

          <el-select
            v-model="typeFilter"
            placeholder="类型筛选"
            clearable
            class="filter-select"
          >
            <el-option label="全部" value="" />
            <el-option label="文本" value="Text" />
            <el-option label="图像" value="Image" />
            <el-option label="音频" value="Audio" />
          </el-select>
        </div>

        <div class="action-right">
          <el-button
            type="primary"
            @click="refreshHistory"
            :loading="isLoading"
            icon="el-icon-refresh"
          >
            刷新数据
          </el-button>
        </div>
      </div>

      <!-- 数据表格 -->
      <div class="data-table">
        <el-table
          :data="filteredRecords"
          v-loading="isLoading"
          stripe
          style="width: 100%"
        >
          <el-table-column prop="content_type" label="类型" width="100">
            <template #default="{ row }">
              <el-tag
                :type="getTypeTagType(row.content_type)"
                size="small"
                class="type-tag"
              >
                {{ row.content_type }}
              </el-tag>
            </template>
          </el-table-column>

          <el-table-column prop="upload_time" label="上传时间" width="180">
            <template #default="{ row }">
              <div class="time-cell">
                <i class="el-icon-time"></i>
                <span>{{ formatTime(row.upload_time) }}</span>
              </div>
            </template>
          </el-table-column>

          <el-table-column prop="user_name" label="用户" width="120" />

          <el-table-column prop="content_status" label="状态" width="120">
            <template #default="{ row }">
              <el-tag
                :type="getStatusTagType(row.content_status)"
                size="small"
                effect="light"
              >
                {{ row.content_status }}
              </el-tag>
            </template>
          </el-table-column>

          <el-table-column prop="is_aigc" label="AIGC检测" width="120">
            <template #default="{ row }">
              <div class="aigc-result">
                <el-tag
                  :type="row.is_aigc === '1' ? 'danger' : 'success'"
                  size="small"
                >
                  {{ row.is_aigc === '1' ? 'AI生成' : '人类创作' }}
                </el-tag>
                <span v-if="row.score" class="score-text">
                  {{ row.score }}%
                </span>
              </div>
            </template>
          </el-table-column>

          <el-table-column prop="detection_method" label="检测方法" width="160" />

          <el-table-column prop="score" label="置信度" width="120">
            <template #default="{ row }">
              <div class="confidence-cell">
                <el-progress
                  v-if="row.score"
                  :percentage="parseFloat(row.score)"
                  :color="getConfidenceColor(row.score)"
                  :show-text="false"
                  class="confidence-bar"
                />
                <span class="confidence-text">{{ row.score || 'N/A' }}</span>
              </div>
            </template>
          </el-table-column>

          <el-table-column label="操作" width="180" fixed="right">
            <template #default="{ row }">
              <div class="action-buttons">
                <el-button
                  type="primary"
                  size="small"
                  @click="viewDetails(row)"
                  icon="el-icon-view"
                >
                  查看
                </el-button>
                <el-button
                  type="danger"
                  size="small"
                  @click="confirmDelete(row)"
                  icon="el-icon-delete"
                >
                  删除
                </el-button>
              </div>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 分页 -->
      <div class="pagination-wrapper">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="perPage"
          :total="totalItems"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
          class="history-pagination"
        />
      </div>
    </main>

    <!-- 查看详情对话框 -->
    <el-dialog
      v-model="detailVisible"
      title="检测详情"
      width="600px"
    >
      <div v-if="selectedRecord" class="detail-content">
        <div class="detail-section">
          <h3>基本信息</h3>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="内容ID">
              {{ selectedRecord.content_id }}
            </el-descriptions-item>
            <el-descriptions-item label="类型">
              <el-tag :type="getTypeTagType(selectedRecord.content_type)">
                {{ selectedRecord.content_type }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="上传时间">
              {{ formatTime(selectedRecord.upload_time) }}
            </el-descriptions-item>
            <el-descriptions-item label="用户">
              {{ selectedRecord.user_name }}
            </el-descriptions-item>
          </el-descriptions>
        </div>

        <div class="detail-section">
          <h3>检测结果</h3>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="是否AIGC">
              <el-tag :type="selectedRecord.is_aigc === '1' ? 'danger' : 'success'">
                {{ selectedRecord.is_aigc === '1' ? 'AI生成' : '人类创作' }}
              </el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="置信度">
              <div class="detail-confidence">
                <el-progress
                  :percentage="parseFloat(selectedRecord.score || 0)"
                  :color="getConfidenceColor(selectedRecord.score)"
                  class="detail-progress"
                />
                <span class="detail-score">{{ selectedRecord.score || 'N/A' }}%</span>
              </div>
            </el-descriptions-item>
            <el-descriptions-item label="检测方法">
              {{ selectedRecord.detection_method || 'N/A' }}
            </el-descriptions-item>
          </el-descriptions>
        </div>
      </div>

      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button
          type="primary"
          @click="viewContent(selectedRecord)"
          v-if="selectedRecord"
        >
          查看内容
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'

const router = useRouter()

// 数据
const historyRecords = ref([])
const dataTypeCounts = ref({})
const isLoading = ref(false)
const detailVisible = ref(false)
const selectedRecord = ref(null)

// 分页和筛选
const currentPage = ref(1)
const perPage = ref(10)
const totalItems = ref(0)
const searchQuery = ref('')
const statusFilter = ref('')
const typeFilter = ref('')

// 计算属性
const filteredRecords = computed(() => {
  return historyRecords.value.filter(record => {
    const matchesSearch = !searchQuery.value ||
      record.content_type.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
      record.detection_method.toLowerCase().includes(searchQuery.value.toLowerCase())

    const matchesStatus = !statusFilter.value || record.content_status === statusFilter.value
    const matchesType = !typeFilter.value || record.content_type === typeFilter.value

    return matchesSearch && matchesStatus && matchesType
  })
})

// 方法
const fetchHistoryRecords = async (page = 1) => {
  isLoading.value = true
  try {
    const response = await axios.get('http://10.180.85.112:5000/back/getUploads', {
      headers: {
        Authorization: `Bearer ${localStorage.getItem('access_token')}`,
      },
      params: {
        page,
        per_page: perPage.value,
        status: statusFilter.value
      },
    })

    if (response.data.success) {
      const data = response.data.data
      historyRecords.value = data.data
      currentPage.value = data.page
      totalItems.value = data.total_items
    } else {
      ElMessage.error('获取历史记录失败')
    }
  } catch (error) {
    console.error('请求失败', error)
    ElMessage.error('获取数据失败')
  } finally {
    isLoading.value = false
  }
}

const fetchDataTypeCounts = async () => {
  try {
    const response = await axios.get('http://10.180.85.112:5000/back/getContentCnt', {
      headers: {
        Authorization: `Bearer ${localStorage.getItem('access_token')}`,
      }
    })

    if (response.data.success) {
      dataTypeCounts.value = response.data.data
    }
  } catch (error) {
    console.error('获取统计数据失败', error)
  }
}

const refreshHistory = () => {
  fetchHistoryRecords(currentPage.value)
  fetchDataTypeCounts()
}

const handlePageChange = (page) => {
  currentPage.value = page
  fetchHistoryRecords(page)
}

const handleSizeChange = (size) => {
  perPage.value = size
  fetchHistoryRecords(1)
}

const clearSearch = () => {
  searchQuery.value = ''
  fetchHistoryRecords(1)
}

const formatTime = (time) => {
  if (!time) return 'N/A'
  return new Date(time).toLocaleString('zh-CN')
}

const getTypeTagType = (type) => {
  const types = {
    Text: '',
    Image: 'success',
    Audio: 'warning'
  }
  return types[type] || 'info'
}

const getStatusTagType = (status) => {
  const types = {
    Pending: 'info',
    Processing: 'warning',
    Completed: 'success',
    Error: 'danger'
  }
  return types[status] || 'info'
}

const getConfidenceColor = (score) => {
  const numScore = parseFloat(score)
  if (numScore >= 80) return '#67C23A'
  if (numScore >= 60) return '#E6A23C'
  return '#F56C6C'
}

const viewDetails = (record) => {
  selectedRecord.value = record
  detailVisible.value = true
}

const viewContent = (record) => {
  if (!record) return

  const baseUrl = 'http://10.180.85.112:5000/'
  let url = record.data

  if (record.content_type === 'Image') {
    window.open(url, '_blank')
  } else {
    if (!url.startsWith('http')) {
      url = baseUrl + url
    }
    window.open(url, '_blank')
  }

  detailVisible.value = false
}

const confirmDelete = async (record) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这条记录吗？删除后无法恢复。',
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
      }
    )

    await deleteRecord(record.content_id)
  } catch {
    // 用户取消
  }
}

const deleteRecord = async (contentId) => {
  try {
    const response = await axios.delete(
      `http://10.180.85.112:5000/back/deleteContent/${contentId}`,
      {
        headers: {
          Authorization: `Bearer ${localStorage.getItem('access_token')}`,
        }
      }
    )

    if (response.data.success) {
      ElMessage.success('删除成功')
      refreshHistory()
    } else {
      ElMessage.error('删除失败')
    }
  } catch (error) {
    console.error('删除记录失败', error)
    ElMessage.error('删除失败')
  }
}

const goToDetectionPage = () => {
  router.push('/main')
}

// 生命周期
onMounted(() => {
  fetchHistoryRecords()
  fetchDataTypeCounts()
})
</script>

<style scoped>
.history-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}

.history-header {
  background: white;
  padding: 30px;
  box-shadow: 0 2px 20px rgba(0, 0, 0, 0.08);
}

.header-content {
  display: flex;
  align-items: flex-start;
  gap: 20px;
  margin-bottom: 30px;
}

.back-btn {
  padding: 10px 20px;
}

.header-title h1 {
  font-size: 28px;
  font-weight: 700;
  color: #333;
  margin: 0 0 8px 0;
}

.header-title p {
  color: #666;
  margin: 0;
}

.header-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 15px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  transition: transform 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  color: white;
}

.stat-icon.total {
  background: linear-gradient(135deg, #667eea, #764ba2);
}

.stat-icon.text {
  background: linear-gradient(135deg, #4facfe, #00f2fe);
}

.stat-icon.image {
  background: linear-gradient(135deg, #43e97b, #38f9d7);
}

.stat-icon.audio {
  background: linear-gradient(135deg, #fa709a, #fee140);
}

.stat-info h3 {
  font-size: 28px;
  font-weight: 700;
  color: #333;
  margin: 0 0 5px 0;
}

.stat-info p {
  color: #666;
  margin: 0;
  font-size: 14px;
}

.history-content {
  max-width: 1400px;
  margin: 30px auto;
  padding: 0 30px;
}

.action-bar {
  background: white;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 15px;
}

.action-left {
  display: flex;
  gap: 15px;
  flex: 1;
}

.search-input {
  width: 300px;
}

.filter-select {
  width: 150px;
}

.data-table {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  margin-bottom: 20px;
}

.time-cell {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #666;
}

.time-cell i {
  color: #999;
}

.type-tag {
  font-weight: 500;
}

.aigc-result {
  display: flex;
  align-items: center;
  gap: 10px;
}

.score-text {
  font-size: 12px;
  color: #999;
}

.confidence-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.confidence-bar {
  flex: 1;
  min-width: 60px;
}

.confidence-text {
  min-width: 40px;
  text-align: right;
  font-weight: 500;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.pagination-wrapper {
  background: white;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  justify-content: center;
}

.history-pagination {
  margin: 0;
}

/* 详情对话框样式 */
.detail-content {
  padding: 10px 0;
}

.detail-section {
  margin-bottom: 25px;
}

.detail-section h3 {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  margin-bottom: 15px;
}

.detail-confidence {
  display: flex;
  align-items: center;
  gap: 15px;
}

.detail-progress {
  flex: 1;
}

.detail-score {
  min-width: 50px;
  text-align: right;
  font-weight: 600;
  color: #333;
}
</style>