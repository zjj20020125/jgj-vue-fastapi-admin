# NCR详情页面通用模板使用说明

## 概述
本方案提供了两种实现方式：
1. **通用模板方案** - 可复用的KPI卡片组件
2. **单独开发方案** - 为每个详情页面创建独立的路由和组件

## 文件结构

```
web/src/
├── components/
│   └── kpi/
│       └── KpiCard.vue          # 通用KPI卡片组件
├── views/
│   └── quality/
│       ├── ncr-overview/        # 原始概览页面（已修改）
│       │   └── index.vue
│       └── ncr-details/         # 详情页面目录
│           ├── route.js         # 路由配置
│           ├── total.vue        # 总NCR数量详情
│           ├── reviewing.vue    # 评审中NCR详情
│           ├── processing.vue   # 处理中NCR详情（占位）
│           └── completion.vue   # 完成率详情（占位）
```

## 通用KPI卡片组件 (KpiCard.vue)

### Props 参数
- `title`: 卡片标题（必需）
- `value`: 显示数值（必需）
- `cardType`: 卡片类型（'total'|'pending'|'processing'|'completion'|'default'）
- `trend`: 趋势方向（'up'|'down'|'stable'）
- `trendValue`: 趋势数值
- `trendText`: 趋势文本
- `routePath`: 点击跳转的路由路径
- `routeParams`: 路由参数

### Events 事件
- `card-click`: 卡片被点击时触发

### 使用示例
```vue
<KpiCard
  title="总NCR数量"
  :value="statistics.total"
  card-type="total"
  trend="up"
  trend-value="12%"
  trend-text="较上月"
  route-path="/quality/ncr-details/total"
  @card-click="handleKpiClick"
/>
```

## 详情页面开发指南

### 1. 创建新的详情页面
复制现有的详情页面模板，修改以下内容：
- 页面标题和描述
- 统计数据展示
- 图表配置
- 表格列定义
- 业务逻辑

### 2. 添加路由配置
在 `route.js` 中添加新的路由项：
```javascript
{
  path: 'new-detail',
  component: () => import('@/views/quality/ncr-details/new-detail.vue'),
  name: 'NcrNewDetail',
  meta: {
    title: '新详情页面',
    icon: 'material-symbols:new-label',
  },
}
```

### 3. 在概览页面中使用
在概览页面中添加新的KPI卡片：
```vue
<KpiCard
  title="新指标"
  :value="newValue"
  card-type="default"
  route-path="/quality/ncr-details/new-detail"
  @card-click="handleKpiClick"
/>
```

## 样式定制

### 卡片主题色
- `card-total`: 蓝绿色渐变 (#4285f4 → #34a853)
- `card-pending`: 黄红色渐变 (#fbbc05 → #ea4335)
- `card-processing`: 蓝黄色渐变 (#4285f4 → #fbbc05)
- `card-completion`: 绿色渐变 (#34a853 → #0f9d58)
- `card-default`: 灰色渐变 (#f5f5f5 → #e0e0e0)

### 自定义样式
可以通过修改组件的CSS类来自定义外观：
```css
.card-custom {
  background: linear-gradient(135deg, #custom-color1 0%, #custom-color2 100%) !important;
}
```

## API集成建议

### 统计数据API
```javascript
// 获取特定类型的NCR统计数据
const response = await api.getNcrStatisticsByType('reviewing')
```

### 列表数据API
```javascript
// 获取详情列表数据
const response = await api.getNcrDetailList({
  type: 'reviewing',
  page: 1,
  pageSize: 10,
  search: keyword
})
```

## 扩展功能

### 1. 权限控制
在路由配置中添加权限标识：
```javascript
meta: {
  title: '详情页面',
  permission: 'quality:ncr:detail:view'
}
```

### 2. 数据缓存
使用Vuex或Pinia缓存详情数据，提升用户体验。

### 3. 实时更新
集成WebSocket实现实时数据更新。

## 注意事项

1. 确保所有详情页面遵循相同的UI设计规范
2. 保持API接口的一致性和稳定性
3. 注意移动端适配
4. 添加适当的加载状态和错误处理
5. 实现合理的分页和搜索功能

## 开发进度

✅ 通用KPI卡片组件  
✅ 路由配置  
✅ 总NCR数量详情页面  
✅ 评审中NCR详情页面  
⏳ 处理中NCR详情页面（占位）  
⏳ 完成率详情页面（占位）  

可根据实际需求逐步完善各个详情页面。