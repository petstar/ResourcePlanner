import { createRouter, createWebHistory } from 'vue-router'
import TeamManagement from '../views/team/TeamManagement.vue'
import FTEManagement from '../views/fte/FTEManagement.vue'
import ProjectManagement from '../views/project/ProjectManagement.vue'
import PioneerManagement from '../views/pioneer/PioneerManagement.vue'
import RoleManagement from '../views/role/RoleManagement.vue'
import AllocationGenerator from '../views/generator/AllocationGenerator.vue'
import FTEPioneerReport from '../views/report/FTEPioneerReport.vue'
import TeamPioneerReport from '../views/report/TeamPioneerReport.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: { template: '<div><h2>通知</h2><p>暂无新通知</p></div>' }
  },
  {
    path: '/teams',
    name: 'TeamManagement',
    component: TeamManagement
  },
  {
    path: '/ftes',
    name: 'FTEManagement',
    component: FTEManagement
  },
  {
    path: '/projects',
    name: 'ProjectManagement',
    component: ProjectManagement
  },
  {
    path: '/pioneers',
    name: 'PioneerManagement',
    component: PioneerManagement
  },
  {
    path: '/roles',
    name: 'RoleManagement',
    component: RoleManagement
  },
  {
    path: '/generator',
    name: 'AllocationGenerator',
    component: AllocationGenerator
  },
  {
    path: '/reports/fte-pioneer',
    name: 'FTEPioneerReport',
    component: FTEPioneerReport
  },
  {
    path: '/reports/team-pioneer',
    name: 'TeamPioneerReport',
    component: TeamPioneerReport
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router