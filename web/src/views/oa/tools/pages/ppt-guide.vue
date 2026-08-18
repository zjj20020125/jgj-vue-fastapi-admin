<template>
  <CommonPage show-footer title="PPT 转换指南">
    <div class="tool-container">
      <!-- 功能说明 -->
      <div class="info-card">
        <p>📽️ 图文说明 PPT 转 PDF/图片/视频的步骤，推荐优质工具列表</p>
      </div>

      <!-- 转换指南 -->
      <div class="guides-section">
        <!-- PPT 转 PDF -->
        <div class="guide-card">
          <div class="guide-header">
            <div class="guide-icon">📄</div>
            <div class="guide-title-section">
              <h3>PPT 转 PDF</h3>
              <p class="guide-desc">将演示文稿转换为便携式文档格式，便于分享和打印</p>
            </div>
          </div>

          <div class="steps-list">
            <div class="step-item">
              <div class="step-number">1</div>
              <div class="step-content">
                <h4>使用 Microsoft PowerPoint</h4>
                <ul>
                  <li>打开 PPT 文件</li>
                  <li>点击"文件" → "另存为"</li>
                  <li>选择保存类型为 "PDF (*.pdf)"</li>
                  <li>点击"选项"设置页面范围和输出质量</li>
                  <li>点击"保存"完成转换</li>
                </ul>
              </div>
            </div>

            <div class="step-item">
              <div class="step-number">2</div>
              <div class="step-content">
                <h4>使用 WPS Office</h4>
                <ul>
                  <li>打开 PPT 文件</li>
                  <li>点击"文件" → "输出为 PDF"</li>
                  <li>设置输出选项（页面范围、质量等）</li>
                  <li>点击"开始输出"</li>
                </ul>
              </div>
            </div>

            <div class="step-item">
              <div class="step-number">3</div>
              <div class="step-content">
                <h4>在线转换工具</h4>
                <ul>
                  <li>访问在线转换网站</li>
                  <li>上传 PPT 文件</li>
                  <li>等待转换完成</li>
                  <li>下载 PDF 文件</li>
                </ul>
              </div>
            </div>
          </div>

          <div class="tools-recommend">
            <h4>🔧 推荐工具</h4>
            <div class="tools-list">
              <div class="tool-item">
                <span class="tool-name">Microsoft PowerPoint</span>
                <span class="tool-rating">⭐⭐⭐⭐⭐</span>
                <span class="tool-tag">官方</span>
              </div>
              <div class="tool-item">
                <span class="tool-name">WPS Office</span>
                <span class="tool-rating">⭐⭐⭐⭐⭐</span>
                <span class="tool-tag">免费</span>
              </div>
              <div class="tool-item">
                <span class="tool-name">iLovePDF</span>
                <span class="tool-rating">⭐⭐⭐⭐</span>
                <span class="tool-tag">在线</span>
              </div>
              <div class="tool-item">
                <span class="tool-name">Smallpdf</span>
                <span class="tool-rating">⭐⭐⭐⭐</span>
                <span class="tool-tag">在线</span>
              </div>
            </div>
          </div>
        </div>

        <!-- PPT 转图片 -->
        <div class="guide-card">
          <div class="guide-header">
            <div class="guide-icon">🖼️</div>
            <div class="guide-title-section">
              <h3>PPT 转图片</h3>
              <p class="guide-desc">将每页幻灯片导出为 JPG 或 PNG 图片格式</p>
            </div>
          </div>

          <div class="steps-list">
            <div class="step-item">
              <div class="step-number">1</div>
              <div class="step-content">
                <h4>使用 PowerPoint 导出</h4>
                <ul>
                  <li>打开 PPT 文件</li>
                  <li>点击"文件" → "另存为"</li>
                  <li>选择格式为 "JPEG" 或 "PNG"</li>
                  <li>选择"所有幻灯片"或"当前幻灯片"</li>
                  <li>指定保存位置并保存</li>
                </ul>
              </div>
            </div>

            <div class="step-item">
              <div class="step-number">2</div>
              <div class="step-content">
                <h4>批量导出技巧</h4>
                <ul>
                  <li>在"另存为"对话框中选择图片格式</li>
                  <li>PowerPoint 会自动为每页创建单独的图片文件</li>
                  <li>文件名格式：幻灯片名 + 序号</li>
                  <li>可在"选项"中设置图片分辨率</li>
                </ul>
              </div>
            </div>
          </div>

          <div class="tools-recommend">
            <h4>🔧 推荐工具</h4>
            <div class="tools-list">
              <div class="tool-item">
                <span class="tool-name">PowerPoint 内置导出</span>
                <span class="tool-rating">⭐⭐⭐⭐⭐</span>
                <span class="tool-tag">最佳</span>
              </div>
              <div class="tool-item">
                <span class="tool-name">Zamzar</span>
                <span class="tool-rating">⭐⭐⭐⭐</span>
                <span class="tool-tag">在线</span>
              </div>
              <div class="tool-item">
                <span class="tool-name">CloudConvert</span>
                <span class="tool-rating">⭐⭐⭐⭐</span>
                <span class="tool-tag">在线</span>
              </div>
            </div>
          </div>
        </div>

        <!-- PPT 转视频 -->
        <div class="guide-card">
          <div class="guide-header">
            <div class="guide-icon">🎬</div>
            <div class="guide-title-section">
              <h3>PPT 转视频</h3>
              <p class="guide-desc">将演示文稿转换为 MP4 或 WMV 视频格式</p>
            </div>
          </div>

          <div class="steps-list">
            <div class="step-item">
              <div class="step-number">1</div>
              <div class="step-content">
                <h4>使用 PowerPoint 创建视频</h4>
                <ul>
                  <li>打开 PPT 文件</li>
                  <li>点击"文件" → "导出" → "创建视频"</li>
                  <li>选择视频质量（4K、1080p、720p 等）</li>
                  <li>设置每张幻灯片的停留时间</li>
                  <li>点击"创建视频"并选择保存位置</li>
                </ul>
              </div>
            </div>

            <div class="step-item">
              <div class="step-number">2</div>
              <div class="step-content">
                <h4>添加旁白和计时</h4>
                <ul>
                  <li>在"幻灯片放映"选项卡中录制旁白</li>
                  <li>设置每张幻灯片的切换效果和时间</li>
                  <li>预览视频效果</li>
                  <li>导出时包含录制的计时和旁白</li>
                </ul>
              </div>
            </div>

            <div class="step-item">
              <div class="step-number">3</div>
              <div class="step-content">
                <h4>优化视频质量</h4>
                <ul>
                  <li>选择合适的分辨率（建议 1080p）</li>
                  <li>调整帧率（通常 30fps 即可）</li>
                  <li>检查动画和过渡效果</li>
                  <li>确保音频清晰无杂音</li>
                </ul>
              </div>
            </div>
          </div>

          <div class="tools-recommend">
            <h4>🔧 推荐工具</h4>
            <div class="tools-list">
              <div class="tool-item">
                <span class="tool-name">PowerPoint 2013+</span>
                <span class="tool-rating">⭐⭐⭐⭐⭐</span>
                <span class="tool-tag">原生支持</span>
              </div>
              <div class="tool-item">
                <span class="tool-name">Camtasia</span>
                <span class="tool-rating">⭐⭐⭐⭐⭐</span>
                <span class="tool-tag">专业</span>
              </div>
              <div class="tool-item">
                <span class="tool-name">OBS Studio</span>
                <span class="tool-rating">⭐⭐⭐⭐</span>
                <span class="tool-tag">免费</span>
              </div>
            </div>
          </div>
        </div>

        <!-- 注意事项 -->
        <div class="tips-card">
          <h3>💡 转换注意事项</h3>
          <div class="tips-list">
            <div class="tip-item">
              <span class="tip-icon">⚠️</span>
              <div class="tip-content">
                <strong>字体嵌入：</strong>如果 PPT 使用了特殊字体，导出前请确保字体已嵌入，避免在其他设备上显示异常
              </div>
            </div>
            <div class="tip-item">
              <span class="tip-icon">🎨</span>
              <div class="tip-content">
                <strong>颜色空间：</strong>PDF 适合打印（CMYK），图片适合屏幕显示（RGB），根据用途选择合适的输出格式
              </div>
            </div>
            <div class="tip-item">
              <span class="tip-icon">📐</span>
              <div class="tip-content">
                <strong>分辨率设置：</strong>打印建议 300 DPI，屏幕显示 72-150 DPI，视频建议 1080p 或更高
              </div>
            </div>
            <div class="tip-item">
              <span class="tip-icon">💾</span>
              <div class="tip-content">
                <strong>文件大小：</strong>高质量输出会产生大文件，根据需要平衡质量和大小
              </div>
            </div>
            <div class="tip-item">
              <span class="tip-icon">🔒</span>
              <div class="tip-content">
                <strong>隐私保护：</strong>使用在线工具时注意文件隐私，敏感文档建议使用本地软件转换
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </CommonPage>
</template>

<script setup>
import CommonPage from '@/components/page/CommonPage.vue'
</script>

<style scoped>
.tool-container {
  max-width: 1000px;
  margin: 0 auto;
}

.info-card {
  background: #f0f9ff;
  border-left: 4px solid #7c3aed;
  padding: 16px;
  border-radius: 8px;
  margin-bottom: 24px;
  color: #303133;
}

.guides-section {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.guide-card {
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 12px;
  padding: 24px;
  transition: all 0.2s ease;
}

.guide-card:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
  border-color: #7c3aed;
}

.guide-header {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 2px solid #f0f0f0;
}

.guide-icon {
  font-size: 48px;
  width: 64px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f3ff;
  border-radius: 12px;
}

.guide-title-section h3 {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.guide-desc {
  color: #909399;
  font-size: 14px;
  line-height: 1.6;
}

.steps-list {
  margin-bottom: 24px;
}

.step-item {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  transition: all 0.2s ease;
}

.step-item:hover {
  background: #f0f9ff;
  transform: translateX(4px);
}

.step-number {
  width: 36px;
  height: 36px;
  background: #7c3aed;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 16px;
  flex-shrink: 0;
}

.step-content {
  flex: 1;
}

.step-content h4 {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
}

.step-content ul {
  list-style: none;
  padding: 0;
}

.step-content li {
  padding: 6px 0 6px 24px;
  position: relative;
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
}

.step-content li::before {
  content: '✓';
  position: absolute;
  left: 0;
  color: #10b981;
  font-weight: bold;
}

.tools-recommend {
  background: #fafafa;
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 20px;
}

.tools-recommend h4 {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 16px;
}

.tools-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 12px;
}

.tool-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 12px;
  background: white;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  transition: all 0.2s ease;
}

.tool-item:hover {
  border-color: #7c3aed;
  box-shadow: 0 2px 8px rgba(124, 58, 237, 0.1);
}

.tool-name {
  font-weight: 600;
  color: #303133;
  font-size: 14px;
}

.tool-rating {
  color: #f59e0b;
  font-size: 14px;
}

.tool-tag {
  display: inline-block;
  padding: 4px 8px;
  background: #f5f3ff;
  color: #7c3aed;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 500;
  text-align: center;
}

.tips-card {
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
  border: 2px solid #f59e0b;
  border-radius: 12px;
  padding: 24px;
}

.tips-card h3 {
  font-size: 18px;
  font-weight: 600;
  color: #92400e;
  margin-bottom: 20px;
}

.tips-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.tip-item {
  display: flex;
  gap: 12px;
  padding: 12px;
  background: rgba(255, 255, 255, 0.7);
  border-radius: 8px;
  transition: all 0.2s ease;
}

.tip-item:hover {
  background: rgba(255, 255, 255, 0.9);
  transform: translateX(4px);
}

.tip-icon {
  font-size: 24px;
  flex-shrink: 0;
}

.tip-content {
  flex: 1;
  color: #78350f;
  font-size: 14px;
  line-height: 1.6;
}

.tip-content strong {
  color: #92400e;
}
</style>
