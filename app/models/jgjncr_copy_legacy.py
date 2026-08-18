from tortoise import fields
from app.models.base import BaseModel, TimestampMixin
from datetime import datetime


class JgjNcrCopyLegacy(BaseModel):
    """
    JGJ NCR副本表 - 现有数据表结构适配器
    """
    # 基本信息
    requestid = fields.IntField(description="请求ID")
    lcbh = fields.CharField(max_length=200, description="流程编号")  # 对应ncr_number
    xmh = fields.CharField(max_length=600, description="项目号")  # 对应project_name
    sscx = fields.CharField(max_length=160, description="所属车型")  # 对应product_name
    gysqc = fields.CharField(max_length=100, description="供应商全称", null=True)  # 对应supplier_name
    
    # 问题描述
    wtfl = fields.CharField(max_length=100, description="问题分类")  # 对应defect_type
    cpbhgztms = fields.CharField(max_length=1000, description="产品不合格状态描述")  # 对应defect_description
    wlbm = fields.CharField(max_length=800, description="物料编码", null=True)  # 对应defect_location
    
    # 时间信息
    cjrq = fields.CharField(max_length=10, description="创建日期")  # 对应discovery_date
    fsrq = fields.CharField(max_length=10, description="发生日期", null=True)  # 对应inspection_date
    
    # 责任信息
    zlry = fields.CharField(max_length=60, description="质量人员")  # 对应inspector
    zrfb = fields.CharField(max_length=60, description="责任分部")  # 对应responsible_department
    wtzrr = fields.CharField(max_length=80, description="问题责任人", null=True)  # 对应responsible_person
    
    # 处理状态
    dqjd = fields.CharField(max_length=40, description="当前阶段")  # 对应status
    psjb = fields.CharField(max_length=8, description="评审级别")  # 对应priority
    
    # 处理措施
    czyjhz = fields.TextField(description="处置意见汇总", null=True)  # 对应corrective_action
    fgczjg = fields.CharField(max_length=120, description="分管处置结果", null=True)  # 对应preventive_action
    jzcswcsj = fields.CharField(max_length=10, description="纠正措施完成时间", null=True)  # 对应action_deadline
    
    # 验证信息
    fgclr = fields.CharField(max_length=60, description="分管处理人", null=True)  # 对应verified_by
    jzcsclr = fields.CharField(max_length=60, description="纠正措施处理人", null=True)  # 对应closed_by
    
    # 系统字段
    cjbm = fields.CharField(max_length=60, description="创建部门")
    fsfb = fields.CharField(max_length=60, description="发送分部")
    bz = fields.CharField(max_length=120, description="备注", null=True)

    class Meta:
        table = "jgjncr_copy"
        table_description = "JGJ不合格品报告副本表(遗留系统)"

    def __str__(self):
        return f"JgjNcrCopyLegacy(id={self.id}, lcbh={self.lcbh}, dqjd={self.dqjd})"

    def to_modern_format(self):
        """转换为现代格式的数据"""
        # 状态映射
        status_mapping = {
            "1-发": "待处理",
            "2-处": "处理中", 
            "3-评": "处理中",
            "4-验": "处理中",
            "5-关": "关闭"
        }
        
        # 优先级映射
        priority_mapping = {
            "Ⅰ": "高",
            "Ⅱ": "中",
            "Ⅲ": "中",
            "Ⅳ": "低"
        }
        
        return {
            "id": self.id,
            "ncr_number": self.lcbh or "",
            "project_name": self.xmh or "",
            "product_name": self.sscx or "",
            "supplier_name": self.gysqc,
            "defect_type": self.wtfl or "",
            "defect_description": self.cpbhgztms or "",
            "defect_location": self.wlbm,
            "discovery_date": self.parse_date(self.cjrq),
            "inspection_date": self.parse_date(self.fsrq),
            "inspector": self.zlry or "",
            "responsible_department": self.zrfb or "",
            "responsible_person": self.wtzrr,
            "status": status_mapping.get(self.dqjd[:2], "待处理"),
            "priority": priority_mapping.get(self.psjb, "中"),
            "corrective_action": self.czyjhz,
            "preventive_action": self.fgczjg,
            "action_deadline": self.parse_date(self.jzcswcsj),
            "verified_by": self.fgclr,
            "closed_by": self.jzcsclr,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
    
    def parse_date(self, date_str):
        """解析日期字符串"""
        if not date_str:
            return None
        try:
            # 处理 YYYY-MM-DD 格式
            if len(date_str) == 10 and date_str[4] == '-' and date_str[7] == '-':
                from datetime import datetime
                return datetime.strptime(date_str, '%Y-%m-%d').date()
        except:
            pass
        return None