---
name: npi_knowledge_base
description: 联想笔记本NPI全流程知识库，包含PDx流程、78周L/T、TPM职责、SIT测试、排程模板等
type: reference
---

# 联想笔记本NPI知识库

## 一、PDx流程与78周L/T生命周期

### PDx阶段定义

| 阶段 | 名称 | 核心活动 | 典型时长 |
|------|------|----------|----------|
| PD0 | 项目立项 | 市场调研、产品定义、可行性分析、立项审批 | 2-4周 |
| PD1 | 产品定义 | PRD完成、ID设计启动、EE/ME架构设计 | 4-6周 |
| PD2 | 详细设计 | 原理图设计、PCB Layout、结构详细设计、模具开发启动 | 6-8周 |
| PD3 | 原型构建 | EVT样机制作与测试 | 6-8周 |
| PD4 | 设计验证 | DVT、问题修复与ECO执行 | 6-8周 |
| PD5 | 生产验证 | PVT、产线试产、良率爬坡 | 6-8周 |
| PD6 | 量产 | MP启动、产能爬坡、品质稳定化 | 持续 |

### 78周L/T分布

```
Week 1-4:     PD0 - 项目立项与概念阶段
Week 5-12:    PD1 - 产品定义阶段
Week 13-22:   PD2 - 详细设计阶段（含模具T0/T1开模）
Week 23-32:   PD3 - EVT工程验证阶段
Week 33-44:   PD4 - DVT设计验证阶段（含模具T2/T3修模）
Week 45-56:   PD5 - PVT生产验证阶段（含模具T4/T5最终修模）
Week 57-65:   PD6 - 量产爬坡阶段
Week 66-78:   稳定量产与首批出货（含物料采购周期）
```

### Gate Review决策门

- Gate 0: 项目批准（Go/No-Go）
- Gate 1: 设计方案锁定
- Gate 2: 设计完成，可进入原型制作
- Gate 3: EVT通过，可进入DVT
- Gate 4: DVT通过，可进入PVT
- Gate 5: PVT通过，可进入量产
- Gate 6: 量产批准

## 二、TPM岗位职责

### TPM是连接研发、供应链、品质、制造的核心枢纽角色

**项目规划阶段（PD0-PD1）：**
- 主导制定NPI Master Schedule
- 组织Kick-off Meeting
- 建立项目沟通机制
- 协调ID/EE/ME/Thermal/SW等多部门资源
- 制定风险管理计划

**设计与验证阶段（PD2-PD4）：**
- 跟踪EVT/DVT/PVT各阶段进度
- 管理ECO流程
- 协调ODM/OEM供应商
- 跟踪Long Lead-time Parts到位
- 主持Bug Triage会议
- 管理PCR流程

**量产阶段（PD5-PD6）：**
- 监控良率爬坡进度
- 协调解决量产遗留问题
- 确保BOM最终版本发布
- 主导项目交接

### TPM标准周工作流程

```
周一：更新项目进度仪表盘
周二：与各功能组同步状态
周三：Bug Review / Issue Tracking
周四：供应商/ODM沟通
周五：周报发送 + 下周计划
```

## 三、SIT测试流程

SIT位于DVT到PVT之间，验证整个系统（硬件+BIOS+Driver+OS+Application）的功能、性能和稳定性。

### SIT测试类型
- 功能测试（Function Test）
- 性能测试（Performance Test）
- 兼容性测试（Compatibility Test）
- 可靠性测试（Reliability Test）
- 电源管理测试（Power Management Test）
- 热管理测试（Thermal Test）
- EMC测试
- 音视频测试

### 缺陷严重度分级
- Critical: 系统崩溃、数据丢失、安全风险
- Major: 主要功能不可用
- Minor: 次要功能异常
- Cosmetic: 外观问题

### 缺陷生命周期
Open → Investigating → Root Cause Found → Fix Implemented → Verified → Closed

## 四、标准排程模板节点

### NPI导入标准节点（按阶段）

**项目启动（PD0-PD1）：**
- 项目立项审批
- 团队组建与角色分工
- PRD/MRD评审
- PDx流程SS O/L制定

**工程准备（PD2）：**
- DFM/DFA评审
- 热设计评审
- EMC设计评审
- 治具设计方案
- 测试方案制定
- SOP工艺文件编写
- BOM确认与物料长周期下单

**试产准备（PD2后期-PD3前期）：**
- 治具制作与验证
- 样品面板下单与跟进（18周面板L/T）
- 产线布局与工位规划
- 测试设备校准与准备
- 物料齐套确认

**EVT试产（PD3）：**
- EVT试产执行
- EVT试产问题收集与分类
- EVT问题整改

**DVT设计验证（PD4）：**
- DVT验证测试
- 可靠性测试（温湿度/振动/跌落）
- DVT问题分析与整改
- 机械变更确认（如有）

**PVT小批量（PD5）：**
- PVT小批量试产
- PVT产线能力验证
- PVT问题整改

**量产爬坡（PD5后期-PD6）：**
- 产能爬坡计划制定
- 产能爬坡执行
- 量产质量指标验证

**量产移交（PD6）：**
- 量产SOP终版确认
- 量产移交评审

## 五、关键物料长周期

| 物料 | 典型L/T |
|------|---------|
| LCD面板 | 12-18周 |
| 模具(T0-T5) | 16-20周 |
| 定制IC | 14-18周 |
| 机壳(CNC/冲压) | 8-12周 |
| 转轴 | 10-14周 |
| 键盘 | 8-10周 |
| 电池模组 | 8-12周 |
| 散热模组 | 6-8周 |

## 六、联想产品线

- ThinkPad: 商务旗舰，X/T/X1系列
- ThinkBook: 主流商务，S/P系列
- ThinkStation: 工作站，P系列
- ThinkSmart: 协作设备

## 七、常见ODM/OEM代工厂

- 联宝（LB）: 联想自有工厂
- 仁宝（Compal）
- 纬创（Wistron）
- 广达（Quanta）
- 和硕（Pegatron）

## 八、排程约束条件

- 标准生命周期：78周
- 面板L/T：通常18周（可卷曲OLED可能更长）
- 治具开发：通常14-21天
- 可靠性测试周期：通常14天（温湿度循环）
- SIT Entry前需要完成所有DVT验证
- 考虑工厂假期（中国：春节、国庆、五一）
- 考虑模具修改周期（T0→T5约16-20周）
