-- 为projects表添加id字段
ALTER TABLE projects ADD COLUMN id BIGINT AUTO_INCREMENT PRIMARY KEY FIRST;

-- 验证表结构
DESCRIBE projects;