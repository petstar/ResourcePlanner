<template>
  <div class="fte-management">
    <div class="header">
      <h2>FTE 管理</h2>
      <el-button type="primary" @click="openCreateDialog">
        <el-icon><Plus /></el-icon>
        新建 FTE
      </el-button>
    </div>

    <el-table :data="ftes" stripe style="width: 100%">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="姓名" width="120" />
      <el-table-column prop="staff_id" label="Staff ID" width="120" />
      <el-table-column prop="role" label="角色" width="120" />
      <el-table-column prop="team_name" label="团队" width="150">
        <template #default="scope">
          {{ scope.row.team_name || '-' }}
        </template>
      </el-table-column>
      <el-table-column prop="service_code" label="Service Code" width="120" />
      <el-table-column prop="country" label="国家/区域" width="100" />
      <el-table-column label="操作" width="180">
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
      :title="isEdit ? '编辑 FTE' : '新建 FTE'"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form :model="form" label-width="120px">
        <el-form-item label="姓名">
          <el-input v-model="form.name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="Staff ID">
          <el-input v-model="form.staff_id" placeholder="如: EMP001" />
        </el-form-item>
        <el-form-item label="角色">
          <el-input v-model="form.role" placeholder="如: 开发工程师, 架构师" />
        </el-form-item>
        <el-form-item label="团队">
          <el-select v-model="form.team_id" placeholder="请选择团队" style="width: 100%">
            <el-option
              v-for="team in teams"
              :key="team.id"
              :label="team.name"
              :value="team.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="Service Code">
          <el-input v-model="form.service_code" placeholder="如: SVCCODE01" />
        </el-form-item>
        <el-form-item label="国家/区域">
          <el-input v-model="form.country" placeholder="如: CN, US, DE" />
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
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Edit, Delete } from '@element-plus/icons-vue'
import fteApi from '../../api/fte'
import teamApi from '../../api/team'

const ftes = ref([])
const teams = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref(null)

const form = ref({
  name: '',
  staff_id: '',
  country: '',
  team_id: null,
  role: '',
  service_code: ''
})

const loadFTES = async () => {
  try {
    const response = await fteApi.getFTES()
    ftes.value = response.data
  } catch (error) {
    ElMessage.error('加载 FTE 列表失败')
  }
}

const loadTeams = async () => {
  try {
    const response = await teamApi.getTeams()
    teams.value = response.data
  } catch (error) {
    ElMessage.error('加载团队列表失败')
  }
}

const openCreateDialog = () => {
  isEdit.value = false
  editingId.value = null
  form.value = {
    name: '',
    staff_id: '',
    country: '',
    team_id: null,
    role: '',
    service_code: ''
  }
  dialogVisible.value = true
}

const openEditDialog = (row) => {
  isEdit.value = true
  editingId.value = row.id
  form.value = {
    name: row.name,
    staff_id: row.staff_id,
    country: row.country,
    team_id: row.team_id,
    role: row.role,
    service_code: row.service_code
  }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!form.value.team_id) {
    ElMessage.warning('请选择团队')
    return
  }
  try {
    if (isEdit.value) {
      await fteApi.updateFTE(editingId.value, form.value)
      ElMessage.success('更新成功')
    } else {
      await fteApi.createFTE(form.value)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    loadFTES()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  }
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个 FTE 吗?', '警告', {
      type: 'warning'
    })
    await fteApi.deleteFTE(id)
    ElMessage.success('删除成功')
    loadFTES()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  loadFTES()
  loadTeams()
})
</script>

<style scoped>
.fte-management {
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
</style>