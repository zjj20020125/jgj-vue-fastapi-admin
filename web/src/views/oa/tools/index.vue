<template>
  <div class="tools-page">
    <!-- 工具列表页面 -->
    <div v-if="$route.path === '/oa/tools'" class="tools-list-wrapper">
      <div class="tools-container">
        <!-- 技术工具类 -->
        <h2 class="category-title">🔧 技术工具</h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          <!-- 工具卡片: Bom表处理 -->
          <div class="tool-card" @click="openTool('bom-process')">
            <div class="tool-icon bg-purple-500">
              <TheIcon icon="carbon:merge" :size="48" />
            </div>
            <h3 class="tool-title">Bom表处理</h3>
            <p class="tool-desc">一键处理Bom表</p>
          </div>

          <!-- 工具卡片: 图纸识别拆分 -->
          <div class="tool-card" @click="openTool('pdf-splitter')">
            <div class="tool-icon bg-cyan-500">
              <TheIcon icon="carbon:crop" :size="48" />
            </div>
            <h3 class="tool-title">图纸识别拆分</h3>
            <p class="tool-desc">智能识别图纸边界，自动拆分多图 PDF</p>
          </div>
        </div>

        <!-- PDF 工具类 -->
        <h2 class="category-title">📄 PDF 工具</h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          <!-- 工具卡片: PDF 合并/拆分 -->
          <div class="tool-card" @click="openTool('pdf-merge-split')">
            <div class="tool-icon bg-purple-500">
              <TheIcon icon="carbon:merge" :size="48" />
            </div>
            <h3 class="tool-title">PDF 合并/拆分</h3>
            <p class="tool-desc">支持多文件拖拽上传，按页范围拆分或合并全部</p>
          </div>

          <!-- 工具卡片 3: PDF 压缩 -->
          <div class="tool-card" @click="openTool('pdf-compress')">
            <div class="tool-icon bg-indigo-500">
              <TheIcon icon="carbon:minimize" :size="48" />
            </div>
            <h3 class="tool-title">PDF 压缩</h3>
            <p class="tool-desc">智能分析文件大小，估算压缩率，推荐最佳方案</p>
          </div>

          <!-- 工具卡片 4: PDF 格式互转 -->
          <div class="tool-card" @click="openTool('pdf-convert')">
            <div class="tool-icon bg-blue-500">
              <TheIcon icon="carbon:arrows-horizontal" :size="48" />
            </div>
            <h3 class="tool-title">PDF 格式互转</h3>
            <p class="tool-desc">PDF 与 Word/Excel/PPT/图片相互转换</p>
          </div>

          <!-- 工具卡片 5: PDF 加密水印 -->
          <div class="tool-card" @click="openTool('pdf-encrypt')">
            <div class="tool-icon bg-red-500">
              <TheIcon icon="carbon:security" :size="48" />
            </div>
            <h3 class="tool-title">PDF 加密水印</h3>
            <p class="tool-desc">密码加密解密，添加自定义文字水印</p>
          </div>

          <!-- 工具卡片 6: PDF 文本提取 -->     
          <div class="tool-card" @click="openTool('pdf-extract-text')">
            <div class="tool-icon bg-amber-500">
              <TheIcon icon="carbon:document-text" :size="48" />
            </div>
            <h3 class="tool-title">PDF 文本提取</h3>
            <p class="tool-desc">提取 PDF 全部文字内容，导出为 TXT</p>
          </div>

          <!-- 工具卡片 7: PDF 图片提取 -->
          <div class="tool-card" @click="openTool('pdf-extract-images')">
            <div class="tool-icon bg-lime-500">
              <TheIcon icon="carbon:image-search" :size="48" />
            </div>
            <h3 class="tool-title">PDF 图片提取</h3>
            <p class="tool-desc">提取 PDF 中所有图片，打包 ZIP 下载</p>
          </div>

          <!-- 工具卡片 8: PDF 页面旋转 --> 
          <div class="tool-card" @click="openTool('pdf-rotate')">
            <div class="tool-icon bg-fuchsia-500">
              <TheIcon icon="carbon:rotate" :size="48" />
            </div>
            <h3 class="tool-title">PDF 页面旋转</h3>
            <p class="tool-desc">指定页面旋转 90/180/270 度</p>
          </div>

          <!-- 工具卡片 9: PDF 元数据编辑 -->
          <div class="tool-card" @click="openTool('pdf-metadata')">
            <div class="tool-icon bg-rose-500">
              <TheIcon icon="carbon:document-unknown" :size="48" />
            </div>
            <h3 class="tool-title">PDF 元数据编辑</h3>
            <p class="tool-desc">查看/修改标题、作者、主题等元数据</p>
          </div>
        </div>

        <!-- Word 工具类 -->
        <h2 class="category-title">📝 Word 工具</h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          <!-- 工具卡片 5: Word 格式转换 -->
          <div class="tool-card" @click="openTool('word-convert')">
            <div class="tool-icon bg-green-500">
              <TheIcon icon="carbon:document-export" :size="48" />
            </div>
            <h3 class="tool-title">Word 格式转换</h3>
            <p class="tool-desc">转换为 PDF/HTML/TXT/Markdown 格式</p>
          </div>

          <!-- 工具卡片 6: 文档差异对比 -->
          <div class="tool-card" @click="openTool('word-diff')">
            <div class="tool-icon bg-orange-500">
              <TheIcon icon="carbon:compare" :size="48" />
            </div>
            <h3 class="tool-title">文档差异对比</h3>
            <p class="tool-desc">LCS 算法逐行对比，高亮显示增删内容</p>
          </div>

          <!-- 工具卡片: Word 文档合并 -->
          <div class="tool-card" @click="openTool('word-merge')">
            <div class="tool-icon bg-emerald-500">
              <TheIcon icon="carbon:document-multiple" :size="48" />
            </div>
            <h3 class="tool-title">Word 文档合并</h3>
            <p class="tool-desc">合并多个 .docx 文件，自动插入分页符</p>
          </div>
        </div>

        <!-- Excel 工具类 -->
        <h2 class="category-title">📊 Excel 工具</h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          <!-- 工具卡片 7: CSV/Excel 处理 -->
          <div class="tool-card" @click="openTool('excel-process')">
            <div class="tool-icon bg-teal-500">
              <TheIcon icon="carbon:table" :size="48" />
            </div>
            <h3 class="tool-title">CSV/Excel 处理</h3>
            <p class="tool-desc">解析 CSV 数据，导出为 JSON/HTML/Markdown</p>
          </div>

          <!-- 工具卡片 8: 数据统计分析 -->
          <div class="tool-card" @click="openTool('excel-stats')">
            <div class="tool-icon bg-cyan-500">
              <TheIcon icon="carbon:chart-bar" :size="48" />
            </div>
            <h3 class="tool-title">数据统计分析</h3>
            <p class="tool-desc">自动计算统计指标，绘制频率分布直方图</p>
          </div>

          <!-- 工具卡片: Excel 文件合并 -->
          <div class="tool-card" @click="openTool('excel-merge')">
            <div class="tool-icon bg-sky-500">
              <TheIcon icon="carbon:table-merge" :size="48" />
            </div>
            <h3 class="tool-title">Excel 文件合并</h3>
            <p class="tool-desc">多工作表模式或数据行合并模式</p>
          </div>
        </div>

        <!-- 通用工具类 -->
        <h2 class="category-title">🛠️ 通用工具</h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          <!-- 工具卡片 9: PPT 转换指南 -->
          <div class="tool-card" @click="openTool('ppt-guide')">
            <div class="tool-icon bg-pink-500">
              <TheIcon icon="carbon:presentation-file" :size="48" />
            </div>
            <h3 class="tool-title">PPT 转换指南</h3>
            <p class="tool-desc">图文说明转换步骤，推荐优质工具列表</p>
          </div>

          <!-- 工具卡片 10: 文本批量处理 -->
          <div class="tool-card" @click="openTool('text-process')">
            <div class="tool-icon bg-yellow-500">
              <TheIcon icon="carbon:text-font" :size="48" />
            </div>
            <h3 class="tool-title">文本批量处理</h3>
            <p class="tool-desc">20+ 文本操作，去重排序编码转换等</p>
          </div>

          <!-- 工具卡片 11: 文件信息查看 -->
          <div class="tool-card" @click="openTool('file-info')">
            <div class="tool-icon bg-gray-500">
              <TheIcon icon="carbon:information" :size="48" />
            </div>
            <h3 class="tool-title">文件信息查看</h3>
            <p class="tool-desc">查看文件名类型大小修改时间 MD5 哈希</p>
          </div>

          <!-- 工具卡片 12: 图片处理 -->
          <div class="tool-card" @click="openTool('image-process')">
            <div class="tool-icon bg-violet-500">
              <TheIcon icon="carbon:image" :size="48" />
            </div>
            <h3 class="tool-title">图片处理</h3>
            <p class="tool-desc">压缩缩放格式转换 Base64 编码，Canvas 本地处理</p>
          </div>

          <!-- 工具卡片: 图片 OCR 识别 -->
          <div class="tool-card" @click="openTool('image-ocr')">
            <div class="tool-icon bg-stone-500">
              <TheIcon icon="carbon:search-locate" :size="48" />
            </div>
            <h3 class="tool-title">图片 OCR 识别</h3>
            <p class="tool-desc">识别图片中的中英文文字，支持多语言</p>
          </div>

          <!-- 工具卡片: JSON 格式化 -->
          <div class="tool-card" @click="openTool('json-format')">
            <div class="tool-icon bg-zinc-500">
              <TheIcon icon="carbon:json" :size="48" />
            </div>
            <h3 class="tool-title">JSON 格式化</h3>
            <p class="tool-desc">JSON 美化、压缩、校验，支持中文</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 子路由页面 -->
    <RouterView v-else />
  </div>
</template>

<script setup>
import { useMessage } from 'naive-ui'
import CommonPage from '@/components/page/CommonPage.vue'
import TheIcon from '@/components/icon/TheIcon.vue'
import { useRouter } from 'vue-router'

const $message = useMessage()
const router = useRouter()

// 打开工具并跳转
const openTool = (toolType) => {
  console.log('点击工具:', toolType)
  const toolRoutes = {
    'bom-process': '/oa/tools/bom-process',
    'pdf-merge-split': '/oa/tools/pdf-merge-split',
    'pdf-compress': '/oa/tools/pdf-compress',
    'pdf-convert': '/oa/tools/pdf-convert',
    'pdf-encrypt': '/oa/tools/pdf-encrypt',
    'pdf-extract-text': '/oa/tools/pdf-extract-text',
    'pdf-extract-images': '/oa/tools/pdf-extract-images',
    'pdf-rotate': '/oa/tools/pdf-rotate',
    'pdf-metadata': '/oa/tools/pdf-metadata',
    'pdf-splitter': 'http://172.16.33.192:3000/pdf-splitter',
    'word-convert': '/oa/tools/word-convert',
    'word-diff': '/oa/tools/word-diff',
    'word-merge': '/oa/tools/word-merge',
    'excel-process': '/oa/tools/excel-process',
    'excel-stats': '/oa/tools/excel-stats',
    'excel-merge': '/oa/tools/excel-merge',
    'ppt-guide': '/oa/tools/ppt-guide',
    'text-process': '/oa/tools/text-process',
    'file-info': '/oa/tools/file-info',
    'image-process': '/oa/tools/image-process',
    'image-ocr': '/oa/tools/image-ocr',
    'json-format': '/oa/tools/json-format',
  }
  
  console.log('路由映射:', toolRoutes[toolType])
  
  if (toolRoutes[toolType]) {
    const target = toolRoutes[toolType]
    // 外部链接用 window.open 在新窗口打开
    if (target.startsWith('http://') || target.startsWith('https://')) {
      window.open(target, '_blank')
      return
    }
    console.log('准备跳转到:', target)
    router.push(target).then(() => {
      console.log('跳转成功')
    }).catch(err => {
      console.error('跳转失败:', err)
      $message.error('跳转失败: ' + err.message)
    })
  } else {
    console.warn('未找到工具路由:', toolType)
    $message.warning(`工具 ${toolType} 开发中...`)
  }
}
</script>

<style scoped>
.tools-page {
  height: 100%;
  overflow-y: auto;
  background: #f5f6fb;
}

.tools-list-wrapper {
  min-height: 100%;
  padding: 20px;
}

.tools-container {
  max-width: 1400px;
  margin: 0 auto;
  padding-bottom: 40px;
}

.category-title {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin: 32px 0 16px 0;
  padding-left: 12px;
  border-left: 4px solid #7c3aed;
}

.category-title:first-child {
  margin-top: 0;
}

.tool-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 32px 24px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  transition: all 0.3s ease;
  border: 2px solid transparent;
}

.tool-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
  border-color: #409EFF;
}

.tool-icon {
  width: 80px;
  height: 80px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  margin-bottom: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.tool-title {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.tool-desc {
  font-size: 14px;
  color: #909399;
  text-align: center;
  line-height: 1.6;
}
</style>
