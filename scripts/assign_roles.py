import sys
sys.path.insert(0, '.')
import asyncio
from tortoise import Tortoise
from app.settings.config import settings
from app.models.admin import Users, Role, Menu

POSITION_ROLE_MAP = [
    (['总经理'], '总经理'),
    (['副总经理'], '副总经理'),
    (['车间主任（专务）'], '专务层级'),
    (['部部长（专务）'], '部门部长'),
    (['质量管理部部长'], '部门部长'),
    (['工艺技术部部长'], '部门部长'),
    (['经营管理部部长'], '部门部长'),
    (['市场营销部部长'], '部门部长'),
    (['车间主任'], '车间主任'),
    (['主任助理'], '车间主任'),
    (['生产L3'], '生产计划'),
    
    (['主管'], '主管'),
    (['工段长'], '工段长'),
    (['组长'], '组长'),
    (['班长'], '班长'),
    (['副班长'], '班长'),
    
    (['主办'], '主办'),
    (['管理员'], '系统管理员'),
    (['专员'], '主办'),
    (['结算员'], '主办'),
    (['外协员'], '主办'),
    (['资料员'], '主办'),
    (['客服主管'], '主办'),
    
    (['工程师'], '技术工程师'),
    (['研发'], '技术工程师'),
    (['工艺'], '技术工程师'),
    (['助理工艺工程师'], '技术工程师'),
    
    (['质量主管'], '质量管理'),
    (['质量技术员'], '质量管理'),
    (['质量主办'], '质量管理'),
    (['检验员'], '质量管理'),
    (['焊接监理'], '质量管理'),
    (['探伤工'], '质量管理'),
    (['体系'], '质量管理'),
    
    (['营销'], '市场营销'),
    (['市场'], '市场营销'),
    (['客户'], '市场营销'),
    (['交付'], '市场营销'),
    (['销售'], '市场营销'),
    
    (['物流'], '物流仓储'),
    (['库管'], '物流仓储'),
    (['天车'], '物流仓储'),
    (['搬运工'], '物流仓储'),
    (['起重工'], '物流仓储'),
    (['配货工'], '物流仓储'),
    (['领料员'], '物流仓储'),
    (['发送'], '物流仓储'),
    (['司机'], '物流仓储'),
    (['转运'], '物流仓储'),
    
    (['采购'], '采购供应'),
    
    (['财务'], '财务成本'),
    (['成本'], '财务成本'),
    (['审计'], '财务成本'),
    (['会计'], '财务成本'),
    
    (['行政'], '行政人事'),
    (['人力资源'], '行政人事'),
    (['招聘'], '行政人事'),
    (['保洁'], '行政人事'),
    
    (['设备'], '设备管理'),
    
    (['ERP'], '信息化'),
    
    (['焊工'], '车间生产人员'),
    (['铆工'], '车间生产人员'),
    (['机器人焊工'], '车间生产人员'),
    (['焊接监理'], '质量管理'),
    
    (['数控操作工'], '车间生产人员'),
    (['数控机加工'], '车间生产人员'),
    (['数控学徒'], '车间生产人员'),
    
    (['钳工'], '车间生产人员'),
    (['装配钳工'], '车间生产人员'),
    (['装配工段'], '车间生产人员'),
    (['组装工段'], '车间生产人员'),
    
    (['打磨工'], '车间生产人员'),
    (['旋压工'], '车间生产人员'),
    (['压型'], '车间生产人员'),
    
    (['生产计划员'], '生产计划'),
    (['生产调度员'], '生产计划'),
    (['生产管理员'], '生产计划'),
    (['计划主办'], '生产计划'),
    (['计划主管'], '生产计划'),
    (['现场'], '生产计划'),
    
    (['项目主办'], '项目管理'),
    (['项目管理员'], '项目管理'),
    (['项目计划员'], '项目管理'),
    
    (['株机售后'], '售后服务'),
    (['异地售后'], '售后服务'),
    (['售后'], '售后服务'),
    
    (['表处'], '表处管理'),
    (['定额'], '定额管理'),
    (['安环'], '安环管理'),
    
    (['管理主办'], '主办'),
    (['管理主管'], '主管'),
    (['综合管理员'], '系统管理员'),
    
    (['锦盛'], '车间生产人员'),
    (['新希望'], '车间生产人员'),
]

EXISTING_ROLES = {'管理员', '超级管理员', '普通用户', '总经理', '副总经理', '主管', '主办', '专务层级'}

def get_role_by_position(position):
    if not position or position.strip() == '':
        return '普通员工'
    for keywords, role_name in POSITION_ROLE_MAP:
        for kw in keywords:
            if kw in position:
                return role_name
    return '普通员工'

async def main():
    await Tortoise.init(config=settings.TORTOISE_ORM)
    
    out = []
    
    sys_menu = await Menu.filter(name='系统管理').first()
    sys_menu_ids = []
    if sys_menu:
        sys_menu_ids.append(sys_menu.id)
        children = await Menu.filter(parent_id=sys_menu.id)
        sys_menu_ids.extend([child.id for child in children])
        out.append(f'系统管理相关菜单IDs: {sys_menu_ids}')
    
    employees = await Users.all()
    out.append(f'员工总数: {len(employees)}')
    
    role_assignments = {}
    for emp in employees:
        role_name = get_role_by_position(emp.position)
        if role_name not in role_assignments:
            role_assignments[role_name] = []
        role_assignments[role_name].append(emp)
    
    out.append(f'\n角色分类 ({len(role_assignments)} 个角色):')
    for role_name in sorted(role_assignments.keys(), key=lambda x: -len(role_assignments[x])):
        emps = role_assignments[role_name]
        sample = [e.name for e in emps[:3]]
        extra = '...' if len(emps) > 3 else ''
        out.append(f'  {role_name}: {len(emps)}人 ({", ".join(sample)}{extra})')
    
    all_menus = await Menu.all()
    basic_menu_ids = [m.id for m in all_menus if m.id not in sys_menu_ids]
    out.append(f'\n基础菜单数（排除系统管理）: {len(basic_menu_ids)}')
    
    # 管理员保留系统管理权限
    admin_role = await Role.filter(name='管理员').first()
    if admin_role:
        for mid in sys_menu_ids:
            menu = await Menu.filter(id=mid).first()
            if menu:
                await admin_role.menus.add(menu)
        out.append('管理员角色已保留系统管理权限')
    
    super_admin = await Role.filter(name='超级管理员').first()
    if super_admin:
        for mid in sys_menu_ids:
            menu = await Menu.filter(id=mid).first()
            if menu:
                await super_admin.menus.add(menu)
        out.append('超级管理员角色已保留系统管理权限')
    
    # 为已有角色移除系统管理权限（除管理员和超级管理员外）
    out.append('\n=== 处理已有角色 ===')
    for role in await Role.all():
        if role.name not in ['管理员', '超级管理员']:
            menus = await role.menus.all()
            removed = 0
            for m in menus:
                if m.id in sys_menu_ids:
                    await role.menus.remove(m)
                    removed += 1
            if removed > 0:
                out.append(f'  从 "{role.name}" 移除了 {removed} 个系统管理菜单')
            else:
                out.append(f'  "{role.name}" 无系统管理菜单 ✅')
    
    created_count = 0
    out.append('\n=== 创建新角色并分配员工 ===')
    for role_name, emps in role_assignments.items():
        if role_name in EXISTING_ROLES:
            role = await Role.filter(name=role_name).first()
            if role:
                for emp in emps:
                    await emp.roles.add(role)
                out.append(f'分配 {len(emps)} 人到已有角色 "{role_name}"')
            continue
        
        role = await Role.filter(name=role_name).first()
        is_new = False
        if not role:
            role = await Role.create(
                name=role_name,
                desc=f'根据职位自动创建的角色，包含 {len(emps)} 人'
            )
            is_new = True
            created_count += 1
        
        for mid in basic_menu_ids:
            menu = await Menu.filter(id=mid).first()
            if menu:
                await role.menus.add(menu)
        
        for mid in sys_menu_ids:
            menu = await Menu.filter(id=mid).first()
            if menu:
                await role.menus.remove(menu)
        
        for emp in emps:
            await emp.roles.add(role)
        
        status = '创建' if is_new else '更新'
        out.append(f'{status}角色 "{role_name}" (ID:{role.id}), 分配 {len(emps)} 人, {len(basic_menu_ids)} 个菜单')
    
    # 最终权限检查
    out.append('\n=== 最终权限检查 ===')
    all_roles = await Role.all()
    for role in all_roles:
        menus = await role.menus.all()
        menu_count = len(menus)
        has_sys = any(m.id in sys_menu_ids for m in menus)
        
        if role.name in ['管理员', '超级管理员']:
            out.append(f'  ✅ {role.name}: {menu_count} 菜单, 含系统管理权限')
        else:
            out.append(f'  ✅ {role.name}: {menu_count} 菜单, 无系统管理权限')
    
    out.append(f'\n✅ 完成！共创建 {created_count} 个新角色，分配 {len(employees)} 名员工。')
    
    with open('scripts/role_assignment_result.txt', 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))
    
    await Tortoise.close_connections()

asyncio.run(main())
