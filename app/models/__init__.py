# 新增 model需要在这里导入
from .admin import *
from .project import Project
from .projects import Projects
from .project_main import ProjectMain
from .project_tasks import ProjectTasks, ProjectTasksSplit
from .quality_issue import QualityIssue, QualityIssueHistory
from .jgjncr_copy import JgjNcrCopy
from .lcoa import Lcoa, SysNodeal, SysClub, SysXiangxi
from .honor import SysDepartment, SysEmployee, DictHonorLevel, HonorInfo, HonorPersonalDetail, HonorCollectiveDetail
from .production import SysWorkCenter, SysSupplier, SysMaterial, ProductionOrderMain, ProductionExceptionDetail, ProductionSectionDetail, WarehouseInventory
from .equipment import OfficeEquipment, EquipmentRepair, EquipmentApply
from .fixed_asset import AssetCategoryDict, FixedAsset
from .quotation import QuotationProduct
from .process_change import ProcessChangeMain, ProcessChangeItem
from .bom import BomFlowRule, MaterialMaster, MaterialGroupDict