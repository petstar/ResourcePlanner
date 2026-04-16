<template>
  <div class="generator-page">
    <div class="header">
      <h2>Project Resource Allocation Generator</h2>
    </div>

    <el-card class="instructions-card">
      <template #header>
        <div class="card-header">
          <span>使用说明</span>
        </div>
      </template>
      <div class="instructions-content">
        <ol>
          <li><strong>选择项目</strong>：从下拉列表中选择需要分配资源的项目</li>
          <li><strong>设置难度系数</strong>：难度系数(1-10)越高，Senior角色的分配比例越高
            <ul>
              <li>Senior系数 ≥ 难度系数 → 该FTE获得Senior级别分配(70%预算)</li>
              <li>Senior系数 &lt; 难度系数 → 该FTE获得Junior级别分配(30%预算)</li>
            </ul>
          </li>
          <li><strong>选择团队成员</strong>：选择参与该项目的FTE成员（可多选）</li>
          <li><strong>生成分配</strong>：点击"生成 Allocation"按钮，系统将自动计算分配方案</li>
          <li><strong>编辑调整</strong>：生成的分配比例可手动调整，确保每月分配总和不超过100%</li>
          <li><strong>保存记录</strong>：确认无误后点击"保存所有到 Pioneer"保存分配记录</li>
        </ol>
        <div class="note">
          <strong>注意：</strong>
          <ul>
            <li>所有FTE的月度分配总和不能超过项目总成本</li>
            <li>Scrum Master角色的月度分配上限为50%</li>
            <li>只生成项目周期内的月份分配</li>
            <li>Amount = 月度分配% × 该月Unit Rate × (1 + VAT%)</li>
          </ul>
        </div>
      </div>
    </el-card>

    <div class="generator-form">
      <el-form :model="form" label-width="140px">
        <el-form-item label="Project">
          <el-select v-model="form.project_id" placeholder="选择项目" style="width: 100%" @change="onProjectChange">
            <el-option
              v-for="project in projects"
              :key="project.id"
              :label="project.name"
              :value="project.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="Difficulty (1-10)">
          <el-input-number v-model="form.difficulty" :min="1" :max="10" />
        </el-form-item>
        <el-form-item label="Team Members">
          <el-select v-model="form.fte_ids" multiple placeholder="选择团队成员" style="width: 100%">
            <el-option
              v-for="fte in availableFtes"
              :key="fte.id"
              :label="`${fte.name} (${fte.staff_id}) - ${fte.team_name}`"
              :value="fte.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleGenerate" :loading="generating">生成 Allocation</el-button>
        </el-form-item>
      </el-form>
    </div>

    <div v-if="generatedData" class="generated-result">
      <el-divider />
      <div class="project-info">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="Project Name">{{ generatedData.project_name }}</el-descriptions-item>
          <el-descriptions-item label="BP">{{ generatedData.project_bp }}</el-descriptions-item>
          <el-descriptions-item label="Start Date">{{ generatedData.project_start }}</el-descriptions-item>
          <el-descriptions-item label="End Date">{{ generatedData.project_end }}</el-descriptions-item>
          <el-descriptions-item label="Project Total Cost">
            <span class="cost-value">${{ formatAmount(generatedData.project_total_cost) }}</span>
          </el-descriptions-item>
          <el-descriptions-item label="Total Usage Amount">
            <span :class="totalUsageClass">${{ formatAmount(calculatedTotalUsage) }}</span>
          </el-descriptions-item>
        </el-descriptions>
        <div v-if="calculatedTotalUsage > generatedData.project_total_cost" class="cost-warning">
          <el-icon><Warning /></el-icon>
          警告：总使用金额 (${{ formatAmount(calculatedTotalUsage) }}) 超过项目总成本 (${{ formatAmount(generatedData.project_total_cost) }})
        </div>
      </div>

      <h4>Generated Allocations (可编辑)</h4>
      <div class="table-wrapper">
        <el-table :data="editableItems" stripe border>
          <el-table-column prop="fte_name" label="FTE Name" width="120" fixed />
          <el-table-column prop="staff_id" label="Staff ID" width="100" />
          <el-table-column prop="team_name" label="Team" width="120" />
          <el-table-column prop="role" label="Role" width="100" />
          <el-table-column prop="senior_coefficient" label="Senior Coef" width="90" />
          <el-table-column v-for="month in monthColumns" :key="month.key" :label="month.label" width="75">
            <template #default="scope">
              <el-input-number
                v-model="scope.row[month.pctKey]"
                :min="0"
                :max="1"
                :step="0.01"
                :precision="2"
                size="small"
                @change="onAllocationChange(scope.$index)"
                controls-position="right"
              />
            </template>
          </el-table-column>
          <el-table-column label="Total %" width="80">
            <template #default="scope">
              <span :class="{ 'warning-text': scope.row.total_pct > 1 }">{{ formatPct(scope.row.total_pct) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="Total Amount" width="100">
            <template #default="scope">{{ formatAmount(scope.row.total_amount) }}</template>
          </el-table-column>
        </el-table>
      </div>

      <div class="action-buttons">
        <el-button type="primary" @click="handleSaveAll" :disabled="calculatedTotalUsage > generatedData.project_total_cost">
          保存所有到 Pioneer
        </el-button>
        <el-button @click="handleReset">重置修改</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElIcon } from 'element-plus'
import { Warning } from '@element-plus/icons-vue'
import pioneerApi from '../../api/pioneer'
import projectApi from '../../api/project'
import fteApi from '../../api/fte'
import teamApi from '../../api/team'

const projects = ref([])
const ftes = ref([])
const teams = ref([])
const generatedData = ref(null)
const generating = ref(false)

const form = ref({
  project_id: null,
  difficulty: 5,
  fte_ids: []
})

const monthColumns = [
  { key: 'jan', label: 'Jan', pctKey: 'jan_pct' },
  { key: 'feb', label: 'Feb', pctKey: 'feb_pct' },
  { key: 'mar', label: 'Mar', pctKey: 'mar_pct' },
  { key: 'apr', label: 'Apr', pctKey: 'apr_pct' },
  { key: 'may', label: 'May', pctKey: 'may_pct' },
  { key: 'jun', label: 'Jun', pctKey: 'jun_pct' },
  { key: 'jul', label: 'Jul', pctKey: 'jul_pct' },
  { key: 'aug', label: 'Aug', pctKey: 'aug_pct' },
  { key: 'sep', label: 'Sep', pctKey: 'sep_pct' },
  { key: 'oct', label: 'Oct', pctKey: 'oct_pct' },
  { key: 'nov', label: 'Nov', pctKey: 'nov_pct' },
  { key: 'dec', label: 'Dec', pctKey: 'dec_pct' }
]

const editableItems = ref([])

const availableFtes = computed(() => {
  return ftes.value.map(fte => {
    const team = teams.value.find(t => t.id === fte.team_id)
    return {
      ...fte,
      team_name: team ? team.name : ''
    }
  })
})

const calculatedTotalUsage = computed(() => {
  if (!editableItems.value.length) return 0
  return editableItems.value.reduce((sum, item) => sum + (item.total_amount || 0), 0)
})

const totalUsageClass = computed(() => {
  if (!generatedData.value) return ''
  if (calculatedTotalUsage.value > generatedData.value.project_total_cost) {
    return 'error-text'
  }
  return 'success-text'
})

const formatPct = (val) => {
  if (val === null || val === undefined) return '-'
  return val.toFixed(2)
}

const formatAmount = (val) => {
  if (val === null || val === undefined) return '-'
  return val.toFixed(2)
}

const onProjectChange = () => {
  generatedData.value = null
  editableItems.value = []
}

const loadProjects = async () => {
  try {
    const response = await projectApi.getProjects()
    projects.value = response.data.filter(p => p.status === 'Active')
  } catch (error) {
    ElMessage.error('加载 Project 列表失败')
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

const getTeamMonthlyRate = (teamId, month) => {
  const team = teams.value.find(t => t.id === teamId)
  if (!team) return 0
  const monthKey = `unit_rate_${month}`
  return team[monthKey] || team.unit_rate || 0
}

const handleGenerate = async () => {
  if (!form.value.project_id) {
    ElMessage.warning('请选择项目')
    return
  }
  if (!form.value.fte_ids.length) {
    ElMessage.warning('请选择团队成员')
    return
  }
  generating.value = true
  try {
    const response = await pioneerApi.generateAllocation(form.value)
    generatedData.value = response.data
    editableItems.value = response.data.items.map(item => ({ ...item }))
    ElMessage.success('生成成功')
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '生成失败')
  } finally {
    generating.value = false
  }
}

const onAllocationChange = (index) => {
  const item = editableItems.value[index]
  const project = generatedData.value
  
  let totalPct = 0
  let totalAmount = 0
  const months = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']
  
  const team = teams.value.find(t => t.id === item.team_id)
  const vat = project ? (project.project_bp ? 0 : 0) : 0
  
  months.forEach(month => {
    const pctKey = `${month}_pct`
    const pct = item[pctKey] || 0
    totalPct += pct
    
    const rate = getTeamMonthlyRate(item.team_id, month)
    totalAmount += pct * rate * (1 + vat / 100)
  })
  
  item.total_pct = Math.round(totalPct * 100) / 100
  item.total_amount = Math.round(totalAmount * 100) / 100
}

  const handleSaveAll = async () => {
  if (!generatedData.value || !editableItems.value.length) {
    ElMessage.warning('没有可保存的数据')
    return
  }
  
  if (calculatedTotalUsage.value > generatedData.value.project_total_cost) {
    ElMessage.error(`总使用金额 ($` + calculatedTotalUsage.value.toFixed(2) + `) 超过项目总成本 ($` + generatedData.value.project_total_cost.toFixed(2) + `)，请修改后重试`)
    return
  }
  
  try {
    for (const item of editableItems.value) {
      await pioneerApi.upsertPioneer({
        fte_id: item.fte_id,
        team_id: item.team_id,
        project_id: form.value.project_id,
        year: item.year,
        jan_pct: item.jan_pct,
        feb_pct: item.feb_pct,
        mar_pct: item.mar_pct,
        apr_pct: item.apr_pct,
        may_pct: item.may_pct,
        jun_pct: item.jun_pct,
        jul_pct: item.jul_pct,
        aug_pct: item.aug_pct,
        sep_pct: item.sep_pct,
        oct_pct: item.oct_pct,
        nov_pct: item.nov_pct,
        dec_pct: item.dec_pct,
        remark: 'Generated by Resource Allocation Generator'
      })
    }
    ElMessage.success('已保存所有 Pioneer 记录')
    generatedData.value = null
    editableItems.value = []
    form.value.fte_ids = []
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '保存失败')
  }
}

const handleReset = () => {
  if (generatedData.value) {
    editableItems.value = generatedData.value.items.map(item => ({ ...item }))
    ElMessage.info('已重置为原始生成数据')
  }
}

onMounted(() => {
  loadProjects()
  loadFtes()
  loadTeams()
})
</script>

<style scoped>
.generator-page {
  padding: 20px;
}
.header {
  margin-bottom: 20px;
}
.header h2 {
  margin: 0;
}
.generator-form {
  max-width: 600px;
  margin-top: 20px;
}
.instructions-card {
  margin-bottom: 20px;
}
.card-header {
  font-weight: bold;
}
.instructions-content {
  font-size: 14px;
  line-height: 1.8;
}
.instructions-content ol {
  margin: 0;
  padding-left: 20px;
}
.instructions-content ul {
  margin: 5px 0;
  padding-left: 20px;
}
.note {
  margin-top: 15px;
  padding: 10px;
  background-color: #f5f5f5;
  border-radius: 4px;
}
.note ul {
  margin: 5px 0;
  padding-left: 20px;
}
.project-info {
  margin-bottom: 20px;
}
.cost-value {
  font-weight: bold;
}
.success-text {
  color: #67C23A;
  font-weight: bold;
}
.error-text {
  color: #F56C6C;
  font-weight: bold;
}
.warning-text {
  color: #E6A23C;
  font-weight: bold;
}
.cost-warning {
  margin-top: 10px;
  padding: 10px;
  background-color: #fef0f0;
  border: 1px solid #F56C6C;
  border-radius: 4px;
  color: #F56C6C;
  display: flex;
  align-items: center;
  gap: 8px;
}
.generated-result h4 {
  margin: 20px 0 10px;
}
.table-wrapper {
  overflow-x: auto;
}
.action-buttons {
  margin-top: 20px;
  display: flex;
  gap: 10px;
}
</style>