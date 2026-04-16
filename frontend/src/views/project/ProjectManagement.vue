<template>
  <div class="project-management">
    <div class="header">
      <h2>Project 管理</h2>
      <el-button type="primary" @click="openCreateDialog">
        <el-icon><Plus /></el-icon>
        新建 Project
      </el-button>
    </div>

    <div class="search-bar">
      <el-input v-model="searchKeyword" placeholder="按 Project name 搜索" style="width: 300px;" clearable @clear="loadProjects" @keyup.enter="handleSearch" />
      <el-button type="primary" @click="handleSearch">搜索</el-button>
    </div>

    <el-table :data="filteredProjects" stripe style="width: 100%">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="名称" width="180" />
      <el-table-column prop="description" label="描述" width="200" show-overflow-tooltip />
      <el-table-column prop="bp" label="BP" width="100" />
      <el-table-column prop="clarity_id" label="Clarity ID" width="120" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="scope">
          <el-tag :type="scope.row.status === 'Active' ? 'success' : 'info'">{{ scope.row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="start_date" label="开始日期" width="120" />
      <el-table-column prop="end_date" label="结束日期" width="120" />
      <el-table-column prop="country" label="国家" width="80" />
      <el-table-column prop="market" label="Market" width="80" />
      <el-table-column prop="vat" label="VAT (%)" width="80" />
      <el-table-column prop="total_hcm" label="Total HCM" width="100" />
      <el-table-column prop="total_cost" label="Total Cost" width="100" />
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="scope">
          <el-button size="small" @click="openEditDialog(scope.row)">
            <el-icon><Edit /></el-icon>
          </el-button>
          <el-button size="small" type="danger" @click="handleDelete(scope.row.id)">
            <el-icon><Delete /></el-icon>
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑 Project' : '新建 Project'" width="600px" :close-on-click-modal="false">
      <el-form :model="form" label-width="120px">
        <el-form-item label="名称">
          <el-input v-model="form.name" placeholder="请输入 Project 名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" placeholder="请输入描述" />
        </el-form-item>
        <el-form-item label="BP">
          <el-input v-model="form.bp" placeholder="如: 2503511" />
        </el-form-item>
        <el-form-item label="Clarity ID">
          <el-input v-model="form.clarity_id" placeholder="Clarity ID" />
        </el-form-item>
        <el-form-item label="Status">
          <el-select v-model="form.status" style="width: 100%">
            <el-option label="Active" value="Active" />
            <el-option label="Inactive" value="Inactive" />
            <el-option label="Completed" value="Completed" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始日期">
          <el-date-picker v-model="form.start_date" type="date" placeholder="选择日期" style="width: 100%" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="结束日期">
          <el-date-picker v-model="form.end_date" type="date" placeholder="选择日期" style="width: 100%" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="Country">
          <el-input v-model="form.country" placeholder="如: CN, US, DE" />
        </el-form-item>
        <el-form-item label="Market">
          <el-input v-model="form.market" placeholder="Market" />
        </el-form-item>
        <el-form-item label="VAT (%)">
          <el-input-number v-model="form.vat" :min="0" :max="100" :precision="2" />
        </el-form-item>
        <el-form-item label="Total HCM">
          <el-input-number v-model="form.total_hcm" :min="0" :precision="2" />
        </el-form-item>
        <el-form-item label="Total Cost">
          <el-input-number v-model="form.total_cost" :min="0" :precision="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Edit, Delete } from '@element-plus/icons-vue'
import projectApi from '../../api/project'

const projects = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const searchKeyword = ref('')

const form = ref({
  name: '',
  description: '',
  start_date: '',
  end_date: '',
  bp: '',
  clarity_id: '',
  status: 'Active',
  total_hcm: 0,
  total_cost: 0,
  market: '',
  country: '',
  vat: 0
})

const filteredProjects = computed(() => {
  if (!searchKeyword.value) return projects.value
  const keyword = searchKeyword.value.toLowerCase()
  return projects.value.filter(p => p.name.toLowerCase().includes(keyword))
})

const loadProjects = async () => {
  try {
    const response = await projectApi.getProjects()
    projects.value = response.data
  } catch (error) {
    ElMessage.error('加载 Project 列表失败')
  }
}

const handleSearch = () => {
}

const openCreateDialog = () => {
  isEdit.value = false
  editingId.value = null
  form.value = {
    name: '',
    description: '',
    start_date: '',
    end_date: '',
    bp: '',
    clarity_id: '',
    status: 'Active',
    total_hcm: 0,
    total_cost: 0,
    market: '',
    country: '',
    vat: 0
  }
  dialogVisible.value = true
}

const openEditDialog = (row) => {
  isEdit.value = true
  editingId.value = row.id
  form.value = { ...row }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  try {
    if (isEdit.value) {
      await projectApi.updateProject(editingId.value, form.value)
      ElMessage.success('更新成功')
    } else {
      await projectApi.createProject(form.value)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    loadProjects()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  }
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个 Project 吗?', '警告', {
      type: 'warning'
    })
    await projectApi.deleteProject(id)
    ElMessage.success('删除成功')
    loadProjects()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  loadProjects()
})
</script>

<style scoped>
.project-management {
  padding: 20px;
}
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.header h2 {
  margin: 0;
}
.search-bar {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}
</style>