-- 创建质量问题表
CREATE TABLE IF NOT EXISTS `quality_issue` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `sequence_number` VARCHAR(50) NOT NULL COMMENT '序号',
  `project_name` VARCHAR(200) NOT NULL COMMENT '项目名称',
  `car_number` VARCHAR(100) NOT NULL COMMENT '车号',
  `process_step` VARCHAR(100) NOT NULL COMMENT '工序',
  `defect_count` INT NOT NULL COMMENT '缺陷个数',
  `defect_photos` TEXT COMMENT '缺陷照片（JSON格式存储）',
  `rework_personnel` VARCHAR(50) NOT NULL COMMENT '返工人员',
  `retest_personnel` VARCHAR(50) NOT NULL COMMENT '复探人员',
  `retest_result` TEXT COMMENT '复探结果',
  `is_active` BOOLEAN DEFAULT 1 COMMENT '是否激活',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted_at` TIMESTAMP NULL,
  UNIQUE KEY `unique_sequence_number` (`sequence_number`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='质量问题表';

-- 创建质量问题历史记录表
CREATE TABLE IF NOT EXISTS `quality_issue_history` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `quality_issue_id` INT NOT NULL COMMENT '质量问题ID',
  `field_name` VARCHAR(50) NOT NULL COMMENT '字段名',
  `old_value` TEXT COMMENT '旧值',
  `new_value` TEXT COMMENT '新值',
  `changed_by` VARCHAR(50) COMMENT '修改人',
  `changed_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  `deleted_at` TIMESTAMP NULL,
  INDEX `idx_quality_issue_id` (`quality_issue_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='质量问题历史记录表';