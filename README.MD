# 项目描述
本项目旨在构建一个Web 应用，针对某机构内部IT人力资源使用方法和工具，提供IT项目人力资源规划和使用情况监控，以方便项目资源使用管理。

# 背景信息

目前，在本机构中，IT项目资源管理和使用情况管理涉及到下面一些概念和名词，已经规划和计算人力资源的方法：

## 名词

__FTE__：Full Time Employee，全职员工。
__HCM__：Head Count Month，一个FTE一个月的工作量, 即是个工作量的指标，也是一个金额的指标，是衡量项目规模和cost的指标。
__Unit Rate__：一个HCM 代表的金额（以USD计算）。不同的team 有不同的unit rate。
__Factor__：一个月包含的工作小时数，不同team 可以有不同的小时数（支持小数，如139.5）， 一名员工一个小时工作量的等值金额=Unit Rate/Factor，是这套管理系统里面最小的工作量单位。default value 144 hours per month。

__team__: 一个团队， 项目可以有多个团队共同完成，不同team 有不同的unit rate和factor，用Service Code 来区分。

__VAT__: 增值税。不同国家的项目收起不同的VAT，不同team的VAT也可能不同（主要取决于team所在的国家和地区）。

__BP__: Billable Product, 可以理解为一个项目使用费用的来源。比如某个项目的资金是来自BP 2503511。多个项目可以使用同一个BP。

__Pioneer__: 一个规划每个员工每个月在各个BP的分配比例的系统。

## 资源规划和监控的方式kong
一个项目所需HCM=项目各个team所需HCM 的总和。
一个项目所需费用 （USD）=项目各个team所需HCM * team unit rate*team's VAT 的总和。

每个财政年份是从第一个年12月1日开始，到下一年的11月30日截止。

每一个IT员工每一个月的所有工作都来自各个项目，所以每个员工每个月都应该100%分配在一个或者多个BP中。

在项目规划阶段，使用一个叫做Pioneer的系统，登记每一个FTE每个月在不同BP的占比。一个FTE可以同时allocate 到不同BP，一个月一个员工在所有BP的分配总和必须是1. 每次Pioneer的提交都是全年所有月份的数据都要提供。

在项目使用阶段，使用一个叫做Clarity的系统，按照实际工作时间登记每个FTE的工时，并登记到于BP挂钩的clarity ID 中。通常周一至周五是工作日，每天工作8小时，所以通常一个月的时间工作小时数是比一个factor 代表的小时多的。也就是说，一个FTE 每个月实际工作量通常都要大于一个HCM所代表的工作量和金额。

# 项目目标

Phase 1：
由于团队成员的数量和项目数量非常多，所以项目需要一个系统来方便规划团队成员在不同项目中的分配，已经Pioneer的规划.

Phase 2：
Clarity 记录登记，项目金额使用情况监测。

Phase 3：
项目预估计算器，根据项目复杂度，计算项目所需HCM，所需费用，不同teams的分配等等。

# 项目内容

## 技术栈
后台：Python 3.12+， FastAPI
数据库：LiteSQL
前端：Vue3,  Element Plus

## 具体设计

### 后台

使用Python FastAPI 构建后台服务，

1）Team management:支持有前端发起的team 数据的创建，修改和删除的数据库Team table的操作。Team name, Service Code 和 Year 这三个字段的组合是唯一的。ying 的字段。

2）FTE management: 支持有前端发起的FTE 数据的创建，修改和删除的数据库FTE table的操作。Staff ID 是唯一的。 

3）Project management: 支持有前端发起的Project 数据的创建，修改和删除的数据库Project table的操作。Name 是唯一的。

4）Pioneer Management: 支持有前端发起的Pioneer 数据的创建，修改和删除的数据库Pioneer table的操作。
同一个FTE同一个project，只能有一条Pioneer record。

4.1）Project Resource Allocation Generator

根据输入的项目，获取项目相关的信息，并且根据输入难度系数，参加项目team的人员，按照项目时间，自动生成一个pioneer的计划。自动生成的pioneer计划需要符合以下要求
一个FTE一个月的cost = team month unit rate * FTE's month allocation * (1+VAT)%
Pioneer 覆盖的月份只在项目开始到结束的月份中。
所有FTE的cost加起来只能少于等于项目的cost，尽量可能接近项目的cost。
难度系数从1到10，难度越大，Senior Role的分配比例要高，难度系数越高，保证senior占比优先于junior role。难度系数和Senior 系数挂钩。
Senior系数越接近难度系数的FTE，占比越高，越优先。
比如项目难度系数为10，参加成员Senior系数为5，7，10，则优先考虑Senior Role的分配比例，如果难度系数是5，而参加成员senior系数为2，10，则优先考虑junior role的分配比例。

一个FTE的cost不能超过team month unit rate * FTE's month allocation * (1+VAT)%
Scrum Master 占比不超过50%。


### 数据库

使用LiteSQL 构建数据库，数据库包含下列表：

- FTE： Name, Staff ID, Country, Team, Role, Service Code.
- Team： Name, Description, Service Code, Unit Rate, Factor, Country(Zone), Year, Jan, Feb, Mar, Apr, May, Jun, Jul, Aug, Sep, Oct, Nov, Dec. （Unit Rate 可以是float。Unit rate 按照年度划分，但也可能每个月不同，所以数据库的表要每年都有一个record，而且每个月的unit rate 都要单独有字段）
- Project: Name, Description, Start Date, End Date, BP, Clarity ID，Status, Total HCM, Total Cost, Marekt， Country，VAT. 
- Pioneer: FTE Name, Staff ID, team Project, Month, BP, Year, Jan Percentage, Feb Percentage, Mar Percentage, Apr Percentage, May Percentage, Jun Percentage, Jul Percentage, Aug Percentage, Sep Percentage, Oct Percentage, Nov Percentage, Dec Percentage，Remark Field (100 length) （Jan-Dec Percentage 是float, 两位小数点，从0到1）
- Role: Role Name, Role Code, Description, Engineering Role (Y/N), Senior Coefficient(1-10).

### VAT 计算方法
VAT 项目所在market（Country）和 team 所在Country 决定，如果team 和market 的国家不同，按照项目所在market 的VAT 计算。


### 前端

使用Vue3 构建前端服务，应使用Element Plus 构建UI。导航和菜单在侧边栏。打开默认页面为一个通知页面，显示最新系统通知信息。

1) Team management:
提供一个Web 页面，用来管理team，默认显示当前数据所有的team，可以增加，删除和修改team数据。可以按照team name 搜索team，可以筛选，批量删除。

2) FTE management:
提供一个Web 页面，用来管理FTE（全职员工），默认显示当前数据所有的FTE，可以增加，删除和修改FTE数据。每个FTE属于某个Team。可以按照FTE name或者Staff ID 搜索FTE，可以筛选，批量删除。

3）Project management:
提供一个Web 页面，用来管理Project，默认显示当前数据所有的Project，可以增加，删除和修改Project数据。可以按照Project name 模糊搜索Project，可以筛选，批量删除。

4) Pioneer management:
提供一个Web 页面，用来管理Pioneer，默认显示当前数据所有的Pioneer，可以增加，删除和修改Pioneer数据。 FTE 的
可以按照Project name 模糊搜索Pioneer，可以筛选，批量删除。
可以按照FTE name 模糊搜索Pioneer，可以筛选，批量删除。
可以按照BP 模糊搜索Pioneer，可以筛选，批量删除。

每个月的allocation 显示为2个小数位的数字，不需要显示百分号。比如0.5.

4.1）Project Resource Allocation Generator
提供web页面，用来自动生成project resource allocation。通过调用后端4.1）对于功能，自动生成一系列Pioneer records，并且显示出来，同时在顶端显示项目的信息。

点击生成按钮之后，弹出页面要求：
- 选择项目
- 选择难度系数
- 选择参加成员

5）Report and View
根据前端请求，从数据库中获取数据，整合数据，返回给前端。

5) Report and View
提供web页面，有多种不同View 来多个维度显示project，team 的resource allocation：

5.1） Individual FTE Pioneer Report
显示某个FTE的Pioneer Report，包含一个FTE 所有的Pionner records，并且连表到team 和 Project table 显示更多信息。
并且提供一个功能，可以将所有相同BP的Pioneer records合并到一个record 中，多个项目冲突的字段，比如Role，Project Name则合并用逗号分隔。

这个View显示下面字段：
- FTE Name
- Staff ID
- Team
- Role
- Service Code
- Country
- Project Name
- BP
- Monthly allocation Percetage（Jan-Dec）

并且显示纵向的统计：每个月的总分配百分比，以及总分配金额。如果每月总数不是1，则高亮提示异常。

5.2） Team Pioneer Report
显示某个team 的Pioneer Report，包含一个team 所有的Pionner records，并且连表到team 和 Project table 显示更多信息。

- Team Name
- Service Code
- Country
- Project Name
- BP
- FTE Name
- Staff ID
- Role
- Monthly allocation Percetage（Jan-Dec）
- Total allocation Percetage
- Total allocation Amount
并且显示纵向的统计：每个月的总分配百分比，以及总分配金额。


6) Role management
提供web页面，用来管理Role，默认显示当前数据所有的Role，可以增加，删除和修改Role数据。Role 可以按照Role name 模糊搜索Role，可以筛选，批量删除。

## 运行项目

### 后端

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173 查看应用。

### 注意事项

- 数据库文件位于 `backend/data/resource_planner.db`（自动创建）
- 如果表结构变更，需删除数据库文件重新初始化
- 后端 API 地址：http://localhost:8000
- API 文档：http://localhost:8000/docs

