<template>
  <n-card 
    :title="title" 
    size="small" 
    :class="cardClass"
    class="kpi-card cursor-pointer hover:shadow-lg transition-all duration-300"
    @click="handleCardClick"
  >
    <div class="chart-card">
      <div :class="valueClass">{{ value }}</div>
      <div class="kpi-trend">
        <span :class="trendClass">{{ trendIcon }} {{ trendValue }}</span>
        <span class="trend-text">{{ trendText }}</span>
      </div>
    </div>
  </n-card>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { NCard } from 'naive-ui'

const props = defineProps({
  title: {
    type: String,
    required: true
  },
  value: {
    type: [String, Number],
    required: true
  },
  cardType: {
    type: String,
    default: 'default', // 'total', 'pending', 'processing', 'completion'
    validator: (value) => ['total', 'pending', 'processing', 'completion', 'default'].includes(value)
  },
  trend: {
    type: String,
    default: 'up', // 'up', 'down', 'stable'
    validator: (value) => ['up', 'down', 'stable'].includes(value)
  },
  trendValue: {
    type: String,
    default: ''
  },
  trendText: {
    type: String,
    default: '较上月'
  },
  routePath: {
    type: String,
    default: ''
  },
  routeParams: {
    type: Object,
    default: () => ({})
  }
})

const emit = defineEmits(['card-click'])

const router = useRouter()

// 计算属性
const cardClass = computed(() => {
  const baseClasses = ['card-base']
  const typeClasses = {
    total: 'card-total',
    pending: 'card-pending', 
    processing: 'card-processing',
    completion: 'card-completion',
    default: 'card-default'
  }
  baseClasses.push(typeClasses[props.cardType] || typeClasses.default)
  return baseClasses.join(' ')
})

const valueClass = computed(() => {
  const baseClass = 'kpi-value'
  const typeClasses = {
    total: 'primary',
    pending: 'warning',
    processing: 'info',
    completion: 'success',
    default: 'default'
  }
  return `${baseClass} ${typeClasses[props.cardType] || typeClasses.default}`
})

const trendClass = computed(() => {
  const baseClass = 'trend'
  const trendClasses = {
    up: 'trend-up',
    down: 'trend-down',
    stable: 'trend-stable'
  }
  return `${baseClass} ${trendClasses[props.trend] || trendClasses.up}`
})

const trendIcon = computed(() => {
  const icons = {
    up: '↑',
    down: '↓',
    stable: '→'
  }
  return icons[props.trend] || icons.up
})

// 方法
function handleCardClick() {
  emit('card-click', {
    title: props.title,
    value: props.value,
    cardType: props.cardType,
    routePath: props.routePath,
    routeParams: props.routeParams
  })
  
  // 如果提供了路由路径，则进行跳转
  if (props.routePath) {
    router.push({
      path: props.routePath,
      query: props.routeParams
    })
  }
}
</script>

<style scoped>
.kpi-card {
  transition: all 0.3s ease;
}

.kpi-card:hover {
  transform: translateY(-2px);
}

.cursor-pointer {
  cursor: pointer;
}

.chart-card {
  text-align: center;
  padding: 20px 0;
}

.kpi-value {
  font-size: 28px;
  font-weight: bold;
  margin-bottom: 8px;
}

.kpi-value.primary { color: white; }
.kpi-value.warning { color: white; }
.kpi-value.info { color: white; }
.kpi-value.success { color: white; }
.kpi-value.default { color: #333; }

.kpi-trend {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  font-size: 12px;
}

.trend-up { color: white; }
.trend-down { color: white; }
.trend-stable { color: rgba(255, 255, 255, 0.8); }
.trend-text { color: rgba(255, 255, 255, 0.8); }

/* 卡片背景色 */
.card-total {
  background: linear-gradient(135deg, #4285f4 0%, #34a853 100%) !important;
  color: white;
}

.card-pending {
  background: linear-gradient(135deg, #fbbc05 0%, #ea4335 100%) !important;
  color: white;
}

.card-processing {
  background: linear-gradient(135deg, #4285f4 0%, #fbbc05 100%) !important;
  color: white;
}

.card-completion {
  background: linear-gradient(135deg, #34a853 0%, #0f9d58 100%) !important;
  color: white;
}

.card-default {
  background: linear-gradient(135deg, #f5f5f5 0%, #e0e0e0 100%) !important;
  color: #333;
}

/* 卡片标题颜色 */
.card-total :deep(.n-card-header__main),
.card-pending :deep(.n-card-header__main),
.card-processing :deep(.n-card-header__main),
.card-completion :deep(.n-card-header__main) {
  color: white !important;
}

.card-default :deep(.n-card-header__main) {
  color: #333 !important;
}
</style>