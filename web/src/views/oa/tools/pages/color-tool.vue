<template>
  <CommonPage show-footer title="颜色选择器">
    <div class="tool-container">
      <el-card class="tool-card">
        <template #header>
          <div class="card-header">
            <span>🎨 颜色选择器</span>
            <el-tag type="primary" size="small">HEX/RGB/HSL 互转</el-tag>
          </div>
        </template>
        <div class="tool-content">
          <div class="color-picker-section">
            <div class="picker-row">
              <label class="form-label">颜色选择</label>
              <el-color-picker v-model="currentColor" show-alpha />
            </div>
            <div class="preview-row">
              <div class="color-preview" :style="{ background: currentColor }"></div>
              <div class="color-info">
                <div><strong>HEX:</strong> {{ currentColor.toUpperCase() }}</div>
                <div><strong>RGB:</strong> {{ rgbText }}</div>
                <div><strong>HSL:</strong> {{ hslText }}</div>
              </div>
            </div>
          </div>

          <el-divider />

          <div class="converter-section">
            <div class="form-group">
              <label class="form-label">HEX 输入</label>
              <el-input v-model="hexInput" placeholder="#FF0000" @keyup.enter="fromHex" />
              <div class="action-buttons">
                <el-button type="primary" @click="fromHex">应用</el-button>
              </div>
            </div>

            <div class="form-group">
              <label class="form-label">RGB 输入</label>
              <div class="rgb-inputs">
                <el-input v-model.number="r" placeholder="R" type="number" :min="0" :max="255" />
                <el-input v-model.number="g" placeholder="G" type="number" :min="0" :max="255" />
                <el-input v-model.number="b" placeholder="B" type="number" :min="0" :max="255" />
                <el-button type="primary" @click="fromRgb">应用</el-button>
              </div>
            </div>
          </div>

          <el-divider />

          <div class="quick-colors">
            <label class="form-label">常用颜色</label>
            <div class="color-grid">
              <div
                v-for="color in presetColors"
                :key="color"
                class="color-swatch"
                :style="{ background: color }"
                :title="color"
                @click="currentColor = color"
              ></div>
            </div>
          </div>

          <div class="result-actions">
            <el-button type="primary" @click="copy(currentColor)">复制 HEX</el-button>
            <el-button @click="copy(rgbText)">复制 RGB</el-button>
            <el-button @click="copy(hslText)">复制 HSL</el-button>
          </div>
        </div>
      </el-card>
    </div>
  </CommonPage>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import CommonPage from '@/components/page/CommonPage.vue'

const currentColor = ref('#409EFF')
const hexInput = ref('#409EFF')
const r = ref(64)
const g = ref(158)
const b = ref(255)

const presetColors = [
  '#000000', '#FFFFFF', '#FF0000', '#00FF00', '#0000FF', '#FFFF00', '#00FFFF', '#FF00FF',
  '#800000', '#008000', '#000080', '#808000', '#008080', '#800080', '#C0C0C0', '#808080',
  '#FFA500', '#A52A2A', '#8B4513', '#2E8B57', '#4169E1', '#9370DB', '#FF69B4', '#FFD700'
]

const rgbText = computed(() => {
  const rgb = hexToRgb(currentColor.value)
  return `rgb(${rgb.r}, ${rgb.g}, ${rgb.b})`
})

const hslText = computed(() => {
  const hsl = rgbToHsl(...Object.values(hexToRgb(currentColor.value)))
  return `hsl(${hsl.h}, ${hsl.s}%, ${hsl.l}%)`
})

function hexToRgb(hex) {
  hex = hex.replace('#', '')
  if (hex.length === 3) {
    hex = hex.split('').map(c => c + c).join('')
  }
  const num = parseInt(hex, 16)
  return {
    r: (num >> 16) & 255,
    g: (num >> 8) & 255,
    b: num & 255
  }
}

function rgbToHsl(r, g, b) {
  r /= 255; g /= 255; b /= 255
  const max = Math.max(r, g, b), min = Math.min(r, g, b)
  let h, s, l = (max + min) / 2
  if (max === min) {
    h = s = 0
  } else {
    const d = max - min
    s = l > 0.5 ? d / (2 - max - min) : d / (max + min)
    switch (max) {
      case r: h = ((g - b) / d + (g < b ? 6 : 0)) / 6; break
      case g: h = ((b - r) / d + 2) / 6; break
      case b: h = ((r - g) / d + 4) / 6; break
    }
  }
  return {
    h: Math.round(h * 360),
    s: Math.round(s * 100),
    l: Math.round(l * 100)
  }
}

const fromHex = () => {
  const hex = hexInput.value.trim()
  if (/^#[0-9A-Fa-f]{6}$/.test(hex) || /^#[0-9A-Fa-f]{3}$/.test(hex)) {
    currentColor.value = hex
  } else {
    ElMessage.warning('请输入有效的 HEX 颜色（如 #FF0000）')
  }
}

const fromRgb = () => {
  if ([r.value, g.value, b.value].every(v => v >= 0 && v <= 255)) {
    const hex = '#' + [r, g, b].map(v => {
      const s = Math.round(v.value).toString(16)
      return s.length === 1 ? '0' + s : s
    }).join('')
    currentColor.value = hex
  } else {
    ElMessage.warning('RGB 值必须在 0-255 之间')
  }
}

watch(currentColor, (val) => {
  const rgb = hexToRgb(val)
  r.value = rgb.r
  g.value = rgb.g
  b.value = rgb.b
  hexInput.value = val.toUpperCase()
})

const copy = (text) => {
  navigator.clipboard.writeText(text)
  ElMessage.success(`已复制: ${text}`)
}
</script>

<style scoped>
.tool-container {
  max-width: 800px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.tool-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.color-picker-section {
  display: flex;
  gap: 24px;
  align-items: flex-start;
}

.picker-row {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.preview-row {
  display: flex;
  gap: 16px;
  align-items: center;
  flex: 1;
}

.color-preview {
  width: 64px;
  height: 64px;
  border-radius: 8px;
  border: 2px solid #e4e7ed;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.color-info {
  line-height: 1.8;
  color: #606266;
  font-family: 'Courier New', monospace;
  font-size: 14px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-label {
  font-size: 14px;
  font-weight: 500;
  color: #606266;
}

.rgb-inputs {
  display: flex;
  gap: 8px;
  align-items: center;
}

.rgb-inputs .el-input {
  width: 80px;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.color-grid {
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: 6px;
}

.color-swatch {
  width: 100%;
  aspect-ratio: 1;
  border-radius: 4px;
  cursor: pointer;
  border: 1px solid #dcdfe6;
  transition: transform 0.15s;
}

.color-swatch:hover {
  transform: scale(1.2);
  z-index: 1;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}

.result-actions {
  display: flex;
  gap: 8px;
}
</style>
