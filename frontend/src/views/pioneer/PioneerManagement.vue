<template>
  <div class="pioneer-management">
    <div class="header">
      <h2>Pioneer 管理</h2>
      <el-button type="primary" @click="openCreateDialog">
        <el-icon><Plus /></el-icon>
        新建 Pioneer
      </el-button>
    </div>

    <div class="filters">
      <el-input v-model="searchFte" placeholder="按 FTE name 搜索" style="width: 200px;" clearable />
      <el-input v-model="searchProject" placeholder="按 Project name 搜索" style="width: 200px;" clearable />
      <el-input v-model="searchBp" placeholder="按 BP 搜索" style="width: 200px;" clearable />
      <el-select v-model="filterYear" placeholder="选择年份" style="width: 150px;" clearable>
        <el-option v-for="year in years" :key="year" :label="year" :value="year" />
      </el-select>
    </div>

    <el-table :data="filteredPioneers" stripe style="width: 100%">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="fte_name" label="FTE Name" width="120" />
      <el-table-column prop="fte_staff_id" label="Staff ID" width="100" />
      <el-table-column prop="team_name" label="Team" width="120" />
      <el-table-column prop="project_name" label="Project" width="150" />
      <el-table-column prop="project_bp" label="BP" width="100" />
      <el-table-column prop="year" label="Year" width="80" />
      <el-table-column label="Jan" width="70">
        <template #default="scope">{{ formatPct(scope.row.jan_pct) }}</template>
      </el-table-column>
      <el-table-column label="Feb" width="70">
        <template #default="scope">{{ formatPct(scope.row.feb_pct) }}</template>
      </el-table-column>
      <el-table-column label="Mar" width="70">
        <template #default="scope">{{ formatPct(scope.row.mar_pct) }}</template>
      </el-table-column>
      <el-table-column label="Apr" width="70">
        <template #default="scope">{{ formatPct(scope.row.apr_pct) }}</template>
      </el-table-column>
      <el-table-column label="May" width="70">
        <template #default="scope">{{ formatPct(scope.row.may_pct) }}</template>
      </el-table-column>
      <el-table-column label="Jun" width="70">
        <template #default="scope">{{ formatPct(scope.row.jun_pct) }}</template>
      </el-table-column>
      <el-table-column label="Jul" width="70">
        <template #default="scope">{{ formatPct(scope.row.jul_pct) }}</template>
      </el-table-column>
      <el-table-column label="Aug" width="70">
        <template #default="scope">{{ formatPct(scope.row.aug_pct) }}</template>
      </el-table-column>
      <el-table-column label="Sep" width="70">
        <template #default="scope">{{ formatPct(scope.row.sep_pct) }}</template>
      </el-table-column>
      <el-table-column label="Oct" width="70">
        <template #default="scope">{{ formatPct(scope.row.oct_pct) }}</template>
      </el-table-column>
      <el-table-column label="Nov" width="70">
        <template #default="scope">{{ formatPct(scope.row.nov_pct) }}</template>
      </el-table-column>
      <el-table-column label="Dec" width="70">
        <template #default="scope">{{ formatPct(scope.row.dec_pct) }}</template>
      </el-table-column>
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

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑 Pioneer' : '新建 Pioneer'" width="800px" :close-on-click-modal="false">
      <el-form :model="form" label-width="100px">
        <el-form-item label="FTE">
          <el-select v-model="form.fte_id" placeholder="选择 FTE" style="width: 100%" @change="onFteChange">
            <el-option v-for="fte in filteredFtes" :key="fte.id" :label="`${fte.name} (${fte.staff_id})`" :value="fte.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="Team">
          <el-select v-model="form.team_id" placeholder="选择 Team" style="width: 100%" @change="onTeamChange">
            <el-option v-for="team in filteredTeams" :key="team.id" :label="team.name" :value="team.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="Project">
          <el-select v-model="form.project_id" placeholder="选择 Project" style="width: 100%">
            <el-option v-for="project in projects" :key="project.id" :label="project.name" :value="project.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="Year">
          <el-select v-model="form.year" placeholder="选择年份" style="width: 100%">
            <el-option v-for="year in years" :key="year" :label="year" :value="year" />
          </el-select>
        </el-form-item>
        <el-form-item label="Monthly %">
          <div class="month-grid">
            <div class="month-item"><label>Jan</label><el-input-number v-model="form.jan_pct" :min="0" :max="1" :step="0.01" :precision="2" size="small" /></div>
            <div class="month-item"><label>Feb</label><el-input-number v-model="form.feb_pct" :min="0" :max="1" :step="0.01" :precision="2" size="small" /></div>
            <div class="month-item"><label>Mar</label><el-input-number v-model="form.mar_pct" :min="0" :max="1" :step="0.01" :precision="2" size="small" /></div>
            <div class="month-item"><label>Apr</label><el-input-number v-model="form.apr_pct" :min="0" :max="1" :step="0.01" :precision="2" size="small" /></div>
            <div class="month-item"><label>May</label><el-input-number v-model="form.may_pct" :min="0" :max="1" :step="0.01" :precision="2" size="small" /></div>
            <div class="month-item"><label>Jun</label><el-input-number v-model="form.jun_pct" :min="0" :max="1" :step="0.01" :precision="2" size="small" /></div>
            <div class="month-item"><label>Jul</label><el-input-number v-model="form.jul_pct" :min="0" :max="1" :step="0.01" :precision="2" size="small" /></div>
            <div class="month-item"><label>Aug</label><el-input-number v-model="form.aug_pct" :min="0" :max="1" :step="0.01" :precision="2" size="small" /></div>
            <div class="month-item"><label>Sep</label><el-input-number v-model="form.sep_pct" :min="0" :max="1" :step="0.01" :precision="2" size="small" /></div>
            <div class="month-item"><label>Oct</label><el-input-number v-model="form.oct_pct" :min="0" :max="1" :step="0.01" :precision="2" size="small" /></div>
            <div class="month-item"><label>Nov</label><el-input-number v-model="form.nov_pct" :min="0" :max="1" :step="0.01" :precision="2" size="small" /></div>
            <div class="month-item"><label>Dec</label><el-input-number v-model="form.dec_pct" :min="0" :max="1" :step="0.01" :precision="2" size="small" /></div>
          </div>
        </el-form-item>
        <el-form-item label="Remark">
          <el-input v-model="form.remark" type="textarea" placeholder="备注" maxlength="100" show-word-limit />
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
import pioneerApi from '../../api/pioneer'
import fteApi from '../../api/fte'
import teamApi from '../../api/team'
import projectApi from '../../api/project'

const pioneers = ref([])
const ftes = ref([])
const teams = ref([])
const projects = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const editingId = ref(null)
const searchFte = ref('')
const searchProject = ref('')
const searchBp = ref('')
const filterYear = ref(null)

const currentYear = new Date().getFullYear()
const years = Array.from({ length: 10 }, (_, i) => currentYear - 2 + i)

const form = ref({
  fte_id: null,
  team_id: null,
  project_id: null,
  year: currentYear,
  jan_pct: 0,
  feb_pct: 0,
  mar_pct: 0,
  apr_pct: 0,
  may_pct: 0,
  jun_pct: 0,
  jul_pct: 0,
  aug_pct: 0,
  sep_pct: 0,
  oct_pct: 0,
  nov_pct: 0,
  dec_pct: 0,
  remark: ''
})

const filteredPioneers = computed(() => {
  return pioneers.value.filter(p => {
    const matchFte = !searchFte.value || (p.fte_name && p.fte_name.toLowerCase().includes(searchFte.value.toLowerCase()))
    const matchProject = !searchProject.value || (p.project_name && p.project_name.toLowerCase().includes(searchProject.value.toLowerCase()))
    const matchBp = !searchBp.value || (p.project_bp && p.project_bp.toLowerCase().includes(searchBp.value.toLowerCase()))
    const matchYear = !filterYear.value || p.year === filterYear.value
    return matchFte && matchProject && matchBp && matchYear
  })
})

const filteredFtes = computed(() => {
  if (!form.value.team_id) return ftes.value
  return ftes.value.filter(fte => fte.team_id === form.value.team_id)
})

const filteredTeams = computed(() => {
  if (!form.value.fte_id) return teams.value
  const selectedFte = ftes.value.find(fte => fte.id === form.value.fte_id)
  if (!selectedFte) return teams.value
  return teams.value.filter(team => team.id === selectedFte.team_id)
})

const onFteChange = (fteId) => {
  if (fteId) {
    const selectedFte = ftes.value.find(fte => fte.id === fteId)
    if (selectedFte && selectedFte.team_id) {
      form.value.team_id = selectedFte.team_id
    }
  }
}

const onTeamChange = (teamId) => {
  if (teamId && form.value.fte_id) {
    const selectedFte = ftes.value.find(fte => fte.id === form.value.fte_id)
    if (!selectedFte || selectedFte.team_id !== teamId) {
      form.value.fte_id = null
    }
  }
}

const formatPct = (val) => {
  if (val === null || val === undefined) return '-'
  return val.toFixed(2)
}

const loadPioneers = async () => {
  try {
    const response = await pioneerApi.getPioneers()
    pioneers.value = response.data
  } catch (error) {
    ElMessage.error('加载 Pioneer 列表失败')
  }
}

const loadFtes = async () => {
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
    ElMessage.error('加载 Team 列表失败')
  }
}

const loadProjects = async () => {
  try {
    const response = await projectApi.getProjects()
    projects.value = response.data
  } catch (error) {
    ElMessage.error('加载 Project 列表失败')
  }
}

const openCreateDialog = () => {
  isEdit.value = false
  editingId.value = null
  form.value = {
    fte_id: null,
    team_id: null,
    project_id: null,
    year: currentYear,
    jan_pct: 0,
    feb_pct: 0,
    mar_pct: 0,
    apr_pct: 0,
    may_pct: 0,
    jun_pct: 0,
    jul_pct: 0,
    aug_pct: 0,
    sep_pct: 0,
    oct_pct: 0,
    nov_pct: 0,
    dec_pct: 0,
    remark: ''
  }
  dialogVisible.value = true
}

const openEditDialog = (row) => {
  isEdit.value = true
  editingId.value = row.id
  form.value = {
    fte_id: row.fte_id,
    team_id: row.team_id,
    project_id: row.project_id,
    year: row.year,
    jan_pct: row.jan_pct,
    feb_pct: row.feb_pct,
    mar_pct: row.mar_pct,
    apr_pct: row.apr_pct,
    may_pct: row.may_pct,
    jun_pct: row.jun_pct,
    jul_pct: row.jul_pct,
    aug_pct: row.aug_pct,
    sep_pct: row.sep_pct,
    oct_pct: row.oct_pct,
    nov_pct: row.nov_pct,
    dec_pct: row.dec_pct,
    remark: row.remark || ''
  }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!form.value.fte_id || !form.value.team_id || !form.value.project_id) {
    ElMessage.warning('请填写所有必填字段')
    return
  }
  try {
    if (isEdit.value) {
      await pioneerApi.updatePioneer(editingId.value, form.value)
      ElMessage.success('更新成功')
    } else {
      await pioneerApi.createPioneer(form.value)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    loadPioneers()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  }
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个 Pioneer 记录吗?', '警告', {
      type: 'warning'
    })
    await pioneerApi.deletePioneer(id)
    ElMessage.success('删除成功')
    loadPioneers()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  loadPioneers()
  loadFtes()
  loadTeams()
  loadProjects()
})
</script>

<style scoped>
.pioneer-management {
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