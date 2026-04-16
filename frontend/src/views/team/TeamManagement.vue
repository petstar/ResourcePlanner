<template>
  <div class="team-management">
    <div class="header">
      <h2>Team 管理</h2>
      <el-button type="primary" @click="openCreateDialog">
        <el-icon><Plus /></el-icon>
        新建 Team
      </el-button>
    </div>

    <el-table :data="teams" stripe style="width: 100%">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="名称" width="150" />
      <el-table-column prop="description" label="描述" width="200" show-overflow-tooltip />
      <el-table-column prop="service_code" label="Service Code" width="120" />
      <el-table-column prop="year" label="Year" width="80" />
      <el-table-column prop="unit_rate" label="Base Rate" width="90" />
      <el-table-column label="Jan" width="70">
        <template #default="scope">{{ scope.row.unit_rate_jan ?? '-' }}</template>
      </el-table-column>
      <el-table-column label="Feb" width="70">
        <template #default="scope">{{ scope.row.unit_rate_feb ?? '-' }}</template>
      </el-table-column>
      <el-table-column label="Mar" width="70">
        <template #default="scope">{{ scope.row.unit_rate_mar ?? '-' }}</template>
      </el-table-column>
      <el-table-column label="Apr" width="70">
        <template #default="scope">{{ scope.row.unit_rate_apr ?? '-' }}</template>
      </el-table-column>
      <el-table-column label="May" width="70">
        <template #default="scope">{{ scope.row.unit_rate_may ?? '-' }}</template>
      </el-table-column>
      <el-table-column label="Jun" width="70">
        <template #default="scope">{{ scope.row.unit_rate_jun ?? '-' }}</template>
      </el-table-column>
      <el-table-column label="Jul" width="70">
        <template #default="scope">{{ scope.row.unit_rate_jul ?? '-' }}</template>
      </el-table-column>
      <el-table-column label="Aug" width="70">
        <template #default="scope">{{ scope.row.unit_rate_aug ?? '-' }}</template>
      </el-table-column>
      <el-table-column label="Sep" width="70">
        <template #default="scope">{{ scope.row.unit_rate_sep ?? '-' }}</template>
      </el-table-column>
      <el-table-column label="Oct" width="70">
        <template #default="scope">{{ scope.row.unit_rate_oct ?? '-' }}</template>
      </el-table-column>
      <el-table-column label="Nov" width="70">
        <template #default="scope">{{ scope.row.unit_rate_nov ?? '-' }}</template>
      </el-table-column>
      <el-table-column label="Dec" width="70">
        <template #default="scope">{{ scope.row.unit_rate_dec ?? '-' }}</template>
      </el-table-column>
      <el-table-column prop="factor" label="Factor (小时)" width="100" />
      <el-table-column prop="country" label="国家/区域" width="100" />
      <el-table-column prop="vat" label="VAT (%)" width="80" />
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
      :title="isEdit ? '编辑 Team' : '新建 Team'"
      width="900px"
      :close-on-click-modal="false"
    >
      <el-form :model="form" label-width="130px">
        <el-form-item label="名称">
          <el-input v-model="form.name" placeholder="请输入 Team 名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" placeholder="请输入描述" />
        </el-form-item>
        <el-form-item label="Service Code">
          <el-input v-model="form.service_code" placeholder="如: SVCCODE01" />
        </el-form-item>
        <el-form-item label="Year">
          <el-select v-model="form.year" placeholder="选择年份" style="width: 100%">
            <el-option v-for="year in years" :key="year" :label="year" :value="year" />
          </el-select>
        </el-form-item>
        <el-form-item label="Unit Rate (USD)">
          <el-input-number v-model="form.unit_rate" :min="0" :precision="2" />
        </el-form-item>
        <el-form-item label="Monthly Rates">
          <div class="month-grid">
            <div class="month-item"><label>Jan</label><el-input-number v-model="form.unit_rate_jan" :min="0" :precision="2" size="small" /></div>
            <div class="month-item"><label>Feb</label><el-input-number v-model="form.unit_rate_feb" :min="0" :precision="2" size="small" /></div>
            <div class="month-item"><label>Mar</label><el-input-number v-model="form.unit_rate_mar" :min="0" :precision="2" size="small" /></div>
            <div class="month-item"><label>Apr</label><el-input-number v-model="form.unit_rate_apr" :min="0" :precision="2" size="small" /></div>
            <div class="month-item"><label>May</label><el-input-number v-model="form.unit_rate_may" :min="0" :precision="2" size="small" /></div>
            <div class="month-item"><label>Jun</label><el-input-number v-model="form.unit_rate_jun" :min="0" :precision="2" size="small" /></div>
            <div class="month-item"><label>Jul</label><el-input-number v-model="form.unit_rate_jul" :min="0" :precision="2" size="small" /></div>
            <div class="month-item"><label>Aug</label><el-input-number v-model="form.unit_rate_aug" :min="0" :precision="2" size="small" /></div>
            <div class="month-item"><label>Sep</label><el-input-number v-model="form.unit_rate_sep" :min="0" :precision="2" size="small" /></div>
            <div class="month-item"><label>Oct</label><el-input-number v-model="form.unit_rate_oct" :min="0" :precision="2" size="small" /></div>
            <div class="month-item"><label>Nov</label><el-input-number v-model="form.unit_rate_nov" :min="0" :precision="2" size="small" /></div>
            <div class="month-item"><label>Dec</label><el-input-number v-model="form.unit_rate_dec" :min="0" :precision="2" size="small" /></div>
          </div>
        </el-form-item>
        <el-form-item label="Factor (小时)">
          <el-input-number v-model="form.factor" :min="0.5" :max="744" :step="0.5" />
        </el-form-item>
        <el-form-item label="国家/区域">
          <el-input v-model="form.country" placeholder="如: CN, US, DE" />
        </el-form-item>
        <el-form-item label="VAT (%)">
          <el-input-number v-model="form.vat" :min="0" :max="100" :precision="2" />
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
import teamApi from '../../api/team'

const teams = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref(null)

const currentYear = new Date().getFullYear()
const years = Array.from({ length: 10 }, (_, i) => currentYear - 2 + i)

const form = ref({
  name: '',
  description: '',
  service_code: '',
  unit_rate: 0,
  unit_rate_jan: null,
  unit_rate_feb: null,
  unit_rate_mar: null,
  unit_rate_apr: null,
  unit_rate_may: null,
  unit_rate_jun: null,
  unit_rate_jul: null,
  unit_rate_aug: null,
  unit_rate_sep: null,
  unit_rate_oct: null,
  unit_rate_nov: null,
  unit_rate_dec: null,
  factor: 144.0,
  country: '',
  vat: 0,
  year: currentYear
})

const loadTeams = async () => {
  try {
    const response = await teamApi.getTeams()
    teams.value = response.data
  } catch (error) {
    ElMessage.error('加载 Team 列表失败')
  }
}

const openCreateDialog = () => {
  isEdit.value = false
  editingId.value = null
  form.value = {
    name: '',
    description: '',
    service_code: '',
    unit_rate: 0,
    unit_rate_jan: null,
    unit_rate_feb: null,
    unit_rate_mar: null,
    unit_rate_apr: null,
    unit_rate_may: null,
    unit_rate_jun: null,
    unit_rate_jul: null,
    unit_rate_aug: null,
    unit_rate_sep: null,
    unit_rate_oct: null,
    unit_rate_nov: null,
    unit_rate_dec: null,
    factor: 144.0,
    country: '',
    vat: 0,
    year: currentYear
  }
  dialogVisible.value = true
}

const openEditDialog = (row) => {
  isEdit.value = true
  editingId.value = row.id
  form.value = {
    name: row.name,
    description: row.description || '',
    service_code: row.service_code,
    unit_rate: row.unit_rate,
    unit_rate_jan: row.unit_rate_jan,
    unit_rate_feb: row.unit_rate_feb,
    unit_rate_mar: row.unit_rate_mar,
    unit_rate_apr: row.unit_rate_apr,
    unit_rate_may: row.unit_rate_may,
    unit_rate_jun: row.unit_rate_jun,
    unit_rate_jul: row.unit_rate_jul,
    unit_rate_aug: row.unit_rate_aug,
    unit_rate_sep: row.unit_rate_sep,
    unit_rate_oct: row.unit_rate_oct,
    unit_rate_nov: row.unit_rate_nov,
    unit_rate_dec: row.unit_rate_dec,
    factor: row.factor,
    country: row.country,
    vat: row.vat,
    year: row.year
  }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  try {
    if (isEdit.value) {
      await teamApi.updateTeam(editingId.value, form.value)
      ElMessage.success('更新成功')
    } else {
      await teamApi.createTeam(form.value)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    loadTeams()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  }
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个 Team 吗?', '警告', {
      type: 'warning'
    })
    await teamApi.deleteTeam(id)
    ElMessage.success('删除成功')
    loadTeams()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  loadTeams()
})
</script>

<style scoped>
.team-management {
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
.month-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 5px;
  width: 100%;
}
.month-item {
  display: flex;
  flex-direction: column;
}
.month-item label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 2px;
}
</style>