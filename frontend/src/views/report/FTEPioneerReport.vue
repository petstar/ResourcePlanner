<template>
  <div class="fte-pioneer-report">
    <div class="header">
      <h2>Individual FTE Pioneer Report</h2>
    </div>

    <div class="filters">
      <el-select v-model="selectedFteId" placeholder="选择 FTE" style="width: 300px;" @change="loadReport">
        <el-option v-for="fte in ftes" :key="fte.id" :label="`${fte.name} (${fte.staff_id})`" :value="fte.id" />
      </el-select>
      <el-button type="primary" @click="loadReport">刷新</el-button>
      <el-button @click="handleMergeBp" :disabled="!reportData.length">合并相同BP</el-button>
    </div>

    <div v-if="selectedFte && reportData.length" class="report-info">
      <el-descriptions :column="3" border>
        <el-descriptions-item label="FTE Name">{{ selectedFte.name }}</el-descriptions-item>
        <el-descriptions-item label="Staff ID">{{ selectedFte.staff_id }}</el-descriptions-item>
        <el-descriptions-item label="Team">{{ reportData[0]?.team_name || '-' }}</el-descriptions-item>
        <el-descriptions-item label="Role">{{ reportData[0]?.role || '-' }}</el-descriptions-item>
        <el-descriptions-item label="Service Code">{{ reportData[0]?.service_code || '-' }}</el-descriptions-item>
        <el-descriptions-item label="Country">{{ reportData[0]?.country || '-' }}</el-descriptions-item>
      </el-descriptions>
    </div>

    <el-table :data="reportData" stripe style="width: 100%" v-if="reportData.length">
      <el-table-column prop="fte_name" label="FTE Name" width="120" />
      <el-table-column prop="staff_id" label="Staff ID" width="100" />
      <el-table-column prop="team_name" label="Team" width="120" />
      <el-table-column prop="role" label="Role" width="100" />
      <el-table-column prop="service_code" label="Service Code" width="120" />
      <el-table-column prop="country" label="Country" width="80" />
      <el-table-column prop="project_name" label="Project Name" width="150" />
      <el-table-column prop="bp" label="BP" width="100" />
      <el-table-column label="Jan" width="80">
        <template #default="scope">{{ formatPct(scope.row.jan_pct) }}</template>
      </el-table-column>
      <el-table-column label="Feb" width="80">
        <template #default="scope">{{ formatPct(scope.row.feb_pct) }}</template>
      </el-table-column>
      <el-table-column label="Mar" width="80">
        <template #default="scope">{{ formatPct(scope.row.mar_pct) }}</template>
      </el-table-column>
      <el-table-column label="Apr" width="80">
        <template #default="scope">{{ formatPct(scope.row.apr_pct) }}</template>
      </el-table-column>
      <el-table-column label="May" width="80">
        <template #default="scope">{{ formatPct(scope.row.may_pct) }}</template>
      </el-table-column>
      <el-table-column label="Jun" width="80">
        <template #default="scope">{{ formatPct(scope.row.jun_pct) }}</template>
      </el-table-column>
      <el-table-column label="Jul" width="80">
        <template #default="scope">{{ formatPct(scope.row.jul_pct) }}</template>
      </el-table-column>
      <el-table-column label="Aug" width="80">
        <template #default="scope">{{ formatPct(scope.row.aug_pct) }}</template>
      </el-table-column>
      <el-table-column label="Sep" width="80">
        <template #default="scope">{{ formatPct(scope.row.sep_pct) }}</template>
      </el-table-column>
      <el-table-column label="Oct" width="80">
        <template #default="scope">{{ formatPct(scope.row.oct_pct) }}</template>
      </el-table-column>
      <el-table-column label="Nov" width="80">
        <template #default="scope">{{ formatPct(scope.row.nov_pct) }}</template>
      </el-table-column>
      <el-table-column label="Dec" width="80">
        <template #default="scope">{{ formatPct(scope.row.dec_pct) }}</template>
      </el-table-column>
      <el-table-column label="Total %" width="100">
        <template #default="scope">
          <span :class="{ 'warning': scope.row.total_pct !== 1 }">{{ formatPct(scope.row.total_pct) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="Total Amount" width="120">
        <template #default="scope">{{ formatAmount(scope.row.total_amount) }}</template>
      </el-table-column>
    </el-table>

    <div v-if="reportData.length" class="monthly-summary">
      <h4>月度汇总</h4>
      <el-table :data="monthlySummary" stripe style="width: 100%">
        <el-table-column prop="label" label="" width="120" />
        <el-table-column prop="fte_name" label="FTE Name" width="120" />
        <el-table-column prop="staff_id" label="Staff ID" width="100" />
        <el-table-column prop="team_name" label="Team" width="120" />
        <el-table-column prop="role" label="Role" width="100" />
        <el-table-column label="Jan" width="80">
          <template #default="scope">
            <span :class="{ 'warning': scope.row.jan_warning }">{{ scope.row.label === 'Allocation' ? formatPct(scope.row.jan_pct) : formatAmount(scope.row.jan_amount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Feb" width="80">
          <template #default="scope">
            <span :class="{ 'warning': scope.row.feb_warning }">{{ scope.row.label === 'Allocation' ? formatPct(scope.row.feb_pct) : formatAmount(scope.row.feb_amount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Mar" width="80">
          <template #default="scope">
            <span :class="{ 'warning': scope.row.mar_warning }">{{ scope.row.label === 'Allocation' ? formatPct(scope.row.mar_pct) : formatAmount(scope.row.mar_amount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Apr" width="80">
          <template #default="scope">
            <span :class="{ 'warning': scope.row.apr_warning }">{{ scope.row.label === 'Allocation' ? formatPct(scope.row.apr_pct) : formatAmount(scope.row.apr_amount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="May" width="80">
          <template #default="scope">
            <span :class="{ 'warning': scope.row.may_warning }">{{ scope.row.label === 'Allocation' ? formatPct(scope.row.may_pct) : formatAmount(scope.row.may_amount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Jun" width="80">
          <template #default="scope">
            <span :class="{ 'warning': scope.row.jun_warning }">{{ scope.row.label === 'Allocation' ? formatPct(scope.row.jun_pct) : formatAmount(scope.row.jun_amount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Jul" width="80">
          <template #default="scope">
            <span :class="{ 'warning': scope.row.jul_warning }">{{ scope.row.label === 'Allocation' ? formatPct(scope.row.jul_pct) : formatAmount(scope.row.jul_amount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Aug" width="80">
          <template #default="scope">
            <span :class="{ 'warning': scope.row.aug_warning }">{{ scope.row.label === 'Allocation' ? formatPct(scope.row.aug_pct) : formatAmount(scope.row.aug_amount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Sep" width="80">
          <template #default="scope">
            <span :class="{ 'warning': scope.row.sep_warning }">{{ scope.row.label === 'Allocation' ? formatPct(scope.row.sep_pct) : formatAmount(scope.row.sep_amount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Oct" width="80">
          <template #default="scope">
            <span :class="{ 'warning': scope.row.oct_warning }">{{ scope.row.label === 'Allocation' ? formatPct(scope.row.oct_pct) : formatAmount(scope.row.oct_amount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Nov" width="80">
          <template #default="scope">
            <span :class="{ 'warning': scope.row.nov_warning }">{{ scope.row.label === 'Allocation' ? formatPct(scope.row.nov_pct) : formatAmount(scope.row.nov_amount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Dec" width="80">
          <template #default="scope">
            <span :class="{ 'warning': scope.row.dec_warning }">{{ scope.row.label === 'Allocation' ? formatPct(scope.row.dec_pct) : formatAmount(scope.row.dec_amount) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="Total" width="100">
          <template #default="scope">
            <span :class="{ 'warning': scope.row.total_warning }">{{ scope.row.label === 'Allocation' ? formatPct(scope.row.total_pct) : formatAmount(scope.row.total_amount) }}</span>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-empty v-if="!selectedFteId" description="请选择 FTE 查看报表" />
    <el-empty v-if="selectedFteId && !reportData.length" description="暂无数据" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import pioneerApi from '../../api/pioneer'
import fteApi from '../../api/fte'

const ftes = ref([])
const selectedFteId = ref(null)
const reportData = ref([])

const selectedFte = computed(() => ftes.value.find(f => f.id === selectedFteId.value))

const monthlySummary = computed(() => {
  if (!reportData.value.length) return []

  const months = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']

  const pctTotals = {}
  const amountTotals = {}
  const warnings = {}
  let grandTotalPct = 0
  let grandTotalAmount = 0

  months.forEach(m => {
    pctTotals[m] = 0
    amountTotals[m] = 0
  })

  reportData.value.forEach(row => {
    months.forEach(m => {
      pctTotals[m] += row[m + '_pct']
      amountTotals[m] += row[m + '_amount']
    })
    grandTotalAmount += row.total_amount
  })

  months.forEach(m => {
    warnings[m] = Math.abs(pctTotals[m] - 1) > 0.001
  })

  grandTotalPct = pctTotals.jan + pctTotals.feb + pctTotals.mar + pctTotals.apr + pctTotals.may + pctTotals.jun +
                  pctTotals.jul + pctTotals.aug + pctTotals.sep + pctTotals.oct + pctTotals.nov + pctTotals.dec

  return [
    {
      label: 'Allocation',
      fte_name: '月度汇总',
      staff_id: '',
      team_name: '',
      role: '',
      jan_pct: pctTotals.jan,
      feb_pct: pctTotals.feb,
      mar_pct: pctTotals.mar,
      apr_pct: pctTotals.apr,
      may_pct: pctTotals.may,
      jun_pct: pctTotals.jun,
      jul_pct: pctTotals.jul,
      aug_pct: pctTotals.aug,
      sep_pct: pctTotals.sep,
      oct_pct: pctTotals.oct,
      nov_pct: pctTotals.nov,
      dec_pct: pctTotals.dec,
      total_pct: grandTotalPct,
      jan_warning: warnings.jan,
      feb_warning: warnings.feb,
      mar_warning: warnings.mar,
      apr_warning: warnings.apr,
      may_warning: warnings.may,
      jun_warning: warnings.jun,
      jul_warning: warnings.jul,
      aug_warning: warnings.aug,
      sep_warning: warnings.sep,
      oct_warning: warnings.oct,
      nov_warning: warnings.nov,
      dec_warning: warnings.dec,
      total_warning: Math.abs(grandTotalPct - 12) > 0.001
    },
    {
      label: 'Amount',
      fte_name: '',
      staff_id: '',
      team_name: '',
      role: '',
      jan_amount: amountTotals.jan,
      feb_amount: amountTotals.feb,
      mar_amount: amountTotals.mar,
      apr_amount: amountTotals.apr,
      may_amount: amountTotals.may,
      jun_amount: amountTotals.jun,
      jul_amount: amountTotals.jul,
      aug_amount: amountTotals.aug,
      sep_amount: amountTotals.sep,
      oct_amount: amountTotals.oct,
      nov_amount: amountTotals.nov,
      dec_amount: amountTotals.dec,
      total_amount: grandTotalAmount
    }
  ]
})

const formatPct = (val) => {
  if (val === null || val === undefined) return '-'
  return val.toFixed(2)
}

const formatAmount = (val) => {
  if (val === null || val === undefined) return '-'
  return val.toFixed(2)
}

const loadFtes = async () => {
  try {
    const response = await fteApi.getFTES()
    ftes.value = response.data
  } catch (error) {
    ElMessage.error('加载 FTE 列表失败')
  }
}

const loadReport = async () => {
  if (!selectedFteId.value) return
  try {
    const response = await pioneerApi.getFteReport(selectedFteId.value)
    reportData.value = response.data
  } catch (error) {
    ElMessage.error('加载报表失败')
  }
}

const handleMergeBp = () => {
  const bpMap = new Map()
  reportData.value.forEach(row => {
    const key = row.bp
    if (bpMap.has(key)) {
      const existing = bpMap.get(key)
      const months = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']
      months.forEach(m => {
        existing[m + '_pct'] += row[m + '_pct']
      })
      existing.total_pct += row.total_pct
      existing.total_amount += row.total_amount
      existing.project_name = [...new Set([existing.project_name, row.project_name].filter(Boolean))].join(', ')
      existing.role = [...new Set([existing.role, row.role].filter(Boolean))].join(', ')
    } else {
      bpMap.set(key, { ...row })
    }
  })
  reportData.value = Array.from(bpMap.values())
  ElMessage.success('已合并相同 BP 的记录')
}

onMounted(() => {
  loadFtes()
})
</script>

<style scoped>
.fte-pioneer-report {
  padding: 20px;
}
.header {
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
.report-info {
  margin-bottom: 20px;
}
.monthly-summary {
  margin-top: 30px;
}
.monthly-summary h4 {
  margin-bottom: 10px;
}
.warning {
  color: #F56C6C;
  font-weight: bold;
  background-color: #fef0f0;
  padding: 2px 4px;
  border-radius: 4px;
  border: 1px solid #F56C6C;
}
</style>