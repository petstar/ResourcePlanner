<template>
  <div class="role-management">
    <div class="header">
      <h2>Role 管理</h2>
      <el-button type="primary" @click="openCreateDialog">
        <el-icon><Plus /></el-icon>
        新建 Role
      </el-button>
    </div>

    <div class="filters">
      <el-input v-model="searchName" placeholder="按 Role name 搜索" style="width: 200px;" clearable />
    </div>

    <el-table :data="filteredRoles" stripe style="width: 100%">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="Role Name" width="150" />
      <el-table-column prop="code" label="Role Code" width="120" />
      <el-table-column prop="description" label="Description" width="200" show-overflow-tooltip />
      <el-table-column prop="is_engineering" label="Engineering Role" width="120">
        <template #default="scope">
          {{ scope.row.is_engineering ? '是' : '否' }}
        </template>
      </el-table-column>
      <el-table-column prop="senior_coefficient" label="Senior Coefficient" width="130" />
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

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑 Role' : '新建 Role'"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form :model="form" label-width="140px">
        <el-form-item label="Role Name">
          <el-input v-model="form.name" placeholder="如: Engineer, Architect" />
        </el-form-item>
        <el-form-item label="Role Code">
          <el-input v-model="form.code" placeholder="如: ENG, ARCH" />
        </el-form-item>
        <el-form-item label="Description">
          <el-input v-model="form.description" type="textarea" placeholder="描述" />
        </el-form-item>
        <el-form-item label="Engineering Role">
          <el-switch v-model="form.is_engineering" />
        </el-form-item>
        <el-form-item label="Senior Coefficient">
          <el-input-number v-model="form.senior_coefficient" :min="1" :max="10" />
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
import roleApi from '../../api/role'

const roles = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const searchName = ref('')

const form = ref({
  name: '',
  code: '',
  description: '',
  is_engineering: false,
  senior_coefficient: 5
})

const filteredRoles = computed(() => {
  return roles.value.filter(r => {
    const matchName = !searchName.value || r.name.toLowerCase().includes(searchName.value.toLowerCase())
    return matchName
  })
})

const loadRoles = async () => {
  try {
    const response = await roleApi.getRoles()
    roles.value = response.data
  } catch (error) {
    ElMessage.error('加载 Role 列表失败')
  }
}

const openCreateDialog = () => {
  isEdit.value = false
  editingId.value = null
  form.value = {
    name: '',
    code: '',
    description: '',
    is_engineering: false,
    senior_coefficient: 5
  }
  dialogVisible.value = true
}

const openEditDialog = (row) => {
  isEdit.value = true
  editingId.value = row.id
  form.value = {
    name: row.name,
    code: row.code,
    description: row.description || '',
    is_engineering: row.is_engineering === 1 || row.is_engineering === true,
    senior_coefficient: row.senior_coefficient
  }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!form.value.name || !form.value.code) {
    ElMessage.warning('请填写必填字段')
    return
  }
  try {
    if (isEdit.value) {
      await roleApi.updateRole(editingId.value, form.value)
      ElMessage.success('更新成功')
    } else {
      await roleApi.createRole(form.value)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    loadRoles()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  }
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个 Role 吗?', '警告', {
      type: 'warning'
    })
    await roleApi.deleteRole(id)
    ElMessage.success('删除成功')
    loadRoles()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  loadRoles()
})
</script>

<style scoped>
.role-management {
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
.filters {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}
</style>