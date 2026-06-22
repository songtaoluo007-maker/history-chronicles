# 《史鉴》MVP技术规格 v1.0

> 目标：4-6周上线，2个时代可玩，验证付费转化。

---

## 一、MVP功能清单

### 必须有（P0）
- [x] 首页：时代卡片+进度展示
- [x] 时代体验：全屏SVG场景+热区探索
- [x] NPC对话：AI驱动的SSE流式对话
- [x] 信物收集：点击热区获得信物+弹窗展示
- [x] 事件旁白：起因→经过→高潮→结局的叙事
- [x] 图鉴页：已收集信物展示
- [x] 本地存储：游戏进度保存

### 应该有（P1）
- [ ] 付费解锁：微信支付H5
- [ ] 分享卡片：生成精美分享图
- [ ] 环境音效：时代氛围音乐
- [ ] 响应式：移动端适配

### 可以有（P2）
- [ ] 因果链：前后期代叙事关联
- [ ] 每日签到：历史知识卡片
- [ ] 成就系统：收集里程碑

---

## 二、数据模型

### 2.1 时代（Era）

```typescript
interface Era {
  id: string                    // 'xia_shang_zhou'
  name: string                  // '夏商周'
  subtitle: string              // '青铜之光——文明的曙光'
  period: string                // 'BC2070-BC256'
  description: string           // 时代简介
  themeColor: string            // '#2D5A27' 青铜绿
  accentColor: string           // '#8B4513' 土黄
  bgMusic: string               // '/audio/era_xsz.mp3'
  isFree: boolean               // true=免费, false=付费
  price: number                 // 0=免费, 6=单时代
  order: number                 // 排序
}
```

### 2.2 场景（Scene）

```typescript
interface Scene {
  id: string                    // 'dayu_flood'
  eraId: string                 // 'xia_shang_zhou'
  name: string                  // '大禹治水'
  subtitle: string              // '三过家门而不入'
  description: string           // 场景描述
  svgPath: string               // '/scenes/dayu_flood.svg'
  hotspots: Hotspot[]           // 热区列表
  narrative: Narrative          // 事件叙事
  order: number                 // 在时代中的顺序
}
```

### 2.3 热区（Hotspot）

```typescript
interface Hotspot {
  id: string                    // 'dayu_npc'
  sceneId: string               // 'dayu_flood'
  type: 'npc' | 'artifact' | 'event'
  x: number                     // 相对坐标 0-100%
  y: number
  width: number
  height: number
  targetId: string              // NPC ID / Artifact ID
  icon: string                  // 热区图标
  pulseColor: string            // 呼吸灯颜色
  unlocked: boolean             // 是否已解锁
}
```

### 2.4 NPC（历史人物）

```typescript
interface Npc {
  id: string                    // 'dayu'
  name: string                  // '大禹'
  title: string                 // '治水英雄，夏朝开国君主'
  eraId: string                 // 'xia_shang_zhou'
  avatar: string                // SVG头像路径
  personality: string           // '沉稳坚毅，三过家门而不入的执着'
  speechStyle: string           // '古朴庄重，多用比喻'
  greeting: string              // 首次对话开场白
  layers: {
    surface: string[]           // 表层对话（首次）
    middle: string[]            // 中层对话（完成1个热区）
    deep: string[]              // 深层对话（完成3个热区）
    monologue: string           // 隐藏独白（收集齐信物）
  }
  knowledge: string[]           // NPC掌握的历史知识点
}
```

### 2.5 信物（Artifact）

```typescript
interface Artifact {
  id: string                    // 'leisi'
  name: string                  // '治水耒耜'
  eraId: string                 // 'xia_shang_zhou'
  sceneId: string               // 'dayu_flood'
  rarity: 'common' | 'rare' | 'legendary'
  description: string           // 信物描述（3句话以内）
  historicalContext: string     // 历史背景
  relationToEvent: string       // 与事件的关联
  image: string                 // 信物图片路径
  collected: boolean            // 是否已收集
  collectedAt?: string          // 收集时间
}
```

### 2.6 事件叙事（Narrative）

```typescript
interface Narrative {
  cause: string                 // 起因
  process: string               // 经过
  climax: string                // 高潮
  ending: string                // 结局
  keyFigures: string[]          // 关键人物
  timePeriod: string            // 时间跨度
  significance: string          // 历史意义
}
```

---

## 三、API设计

### 3.1 时代相关

```
GET  /api/eras                  # 获取所有时代
GET  /api/eras/:id              # 获取单个时代详情
GET  /api/eras/:id/scenes       # 获取时代下的场景
```

### 3.2 场景相关

```
GET  /api/scenes/:id            # 获取场景详情（含热区）
GET  /api/scenes/:id/narrative  # 获取事件叙事
```

### 3.3 NPC对话

```
POST /api/dialogue              # 开始对话（SSE流式）
  Body: { npcId, message, layer? }
  Response: SSE stream
```

### 3.4 信物相关

```
GET  /api/artifacts             # 获取所有信物
POST /api/artifacts/collect     # 收集信物
  Body: { artifactId }
```

### 3.5 进度相关

```
GET  /api/progress              # 获取游戏进度
POST /api/progress/save         # 保存进度
```

---

## 四、页面结构

```
App.vue
├── Home.vue                    # 首页：时代卡片网格
│   ├── EraCard.vue             # 单个时代卡片
│   └── ArtifactPreview.vue     # 信物预览
│
├── Game.vue                    # 游戏主页面
│   ├── SceneIllustration.vue   # 全屏SVG场景
│   ├── HotspotOverlay.vue      # 热区叠加层
│   ├── NpcAvatar.vue           # NPC头像
│   ├── DialoguePanel.vue       # 对话面板
│   ├── NarrativePanel.vue      # 叙事面板
│   └── ArtifactPopup.vue       # 信物收集弹窗
│
├── Gallery.vue                 # 图鉴页
│   ├── ArtifactGrid.vue        # 信物网格
│   ├── ArtifactDetail.vue      # 信物详情
│   └── EraProgress.vue         # 时代进度
│
└── Profile.vue                 # 个人中心
    ├── Settings.vue            # 设置
    └── ShareCard.vue           # 分享卡片
```

---

## 五、夏商周时代数据

### 5.1 场景列表

| # | 场景ID | 名称 | 核心事件 | 信物 |
|---|--------|------|---------|------|
| 1 | dayu_flood | 大禹治水 | 治理黄河洪水 | 治水耒耜 |
| 2 | shang_tang | 商汤灭夏 | 鸣条之战 | 青铜爵 |
| 3 | wu_wang | 武王伐纣 | 牧野之战 | 利簋 |
| 4 | fenghuo | 烽火戏诸侯 | 骊山烽火 | 烽火台残砖 |

### 5.2 NPC列表

| # | NPC ID | 名称 | 身份 | 性格 |
|---|--------|------|------|------|
| 1 | dayu | 大禹 | 治水英雄，夏朝开国君主 | 沉稳坚毅 |
| 2 | daji | 妲己 | 商纣王宠妃 | 复杂多面（非脸谱化） |
| 3 | wu_wang | 周武王 | 周朝开国君主 | 理想主义 |
| 4 | zhou_you | 周幽王 | 西周末代君主 | 荒诞但有悲剧色彩 |

### 5.3 信物列表

| # | 信物ID | 名称 | 稀有度 | 关联场景 |
|---|--------|------|--------|---------|
| 1 | leisi | 治水耒耜 | ⭐ 普通 | 大禹治水 |
| 2 | bronze_jue | 青铜爵 | ⭐⭐ 稀有 | 商汤灭夏 |
| 3 | li_gui | 利簋 | ⭐⭐⭐ 传说 | 武王伐纣 |
| 4 | beacon_brick | 烽火台残砖 | ⭐ 普通 | 烽火戏诸侯 |

---

## 六、技术实现

### 6.1 前端

- Vue 3 + TypeScript + Vite
- 组件化开发
- 本地存储（localStorage）
- SSE对话流

### 6.2 后端

- FastAPI + SQLAlchemy + SQLite
- DeepSeek API对话
- 数据驱动（JSON配置）

### 6.3 部署

- 云服务器（2核4G）
- Nginx反向代理
- 微信H5支付

---

## 七、开发计划

| 周 | 任务 | 产出 |
|----|------|------|
| W1 | 项目搭建+数据模型 | 骨架可运行 |
| W2 | 夏商周4个场景SVG | 场景可展示 |
| W3 | NPC对话+信物收集 | 核心玩法可玩 |
| W4 | 图鉴+进度+首页 | 完整体验 |
| W5 | 付费+分享+优化 | 可上线 |
| W6 | 测试+修复+上线 | MVP上线 |
