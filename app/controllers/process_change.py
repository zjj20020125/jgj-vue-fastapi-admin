from typing import List, Optional, Tuple

from app.core.crud import CRUDBase
from app.models.process_change import ProcessChangeMain, ProcessChangeItem
from app.schemas.process_change import (
    ProcessChangeMain as MainSchema,
    ProcessChangeMainCreate,
    ProcessChangeMainUpdate,
    ProcessChangeItem as ItemSchema,
    ProcessChangeItemCreate,
    ProcessChangeItemUpdate,
)


def _serialize_main(obj: ProcessChangeMain) -> dict:
    return MainSchema.model_validate(obj).model_dump()


def _serialize_item(obj: ProcessChangeItem) -> dict:
    return ItemSchema.model_validate(obj).model_dump()


class ProcessChangeMainController(
    CRUDBase[ProcessChangeMain, ProcessChangeMainCreate, ProcessChangeMainUpdate]
):
    def __init__(self):
        super().__init__(model=ProcessChangeMain)

    async def get_by_change_no(self, change_no: str) -> Optional[ProcessChangeMain]:
        if not change_no:
            return None
        return await self.model.filter(change_no=change_no).first()

    async def list_main(
        self,
        page: int,
        page_size: int,
        change_no: Optional[str] = None,
        process_name: Optional[str] = None,
        initiator: Optional[str] = None,
        change_source: Optional[str] = None,
        process_status: Optional[str] = None,
    ) -> Tuple[int, List[dict]]:
        q = self.model.filter()
        if change_no:
            q = q.filter(change_no__icontains=change_no)
        if process_name:
            q = q.filter(process_name__icontains=process_name)
        if initiator:
            q = q.filter(initiator__icontains=initiator)
        if change_source:
            q = q.filter(change_source=change_source)
        if process_status:
            q = q.filter(process_status=process_status)

        total = await q.count()
        objs = await q.order_by('-launch_time').offset((page - 1) * page_size).limit(page_size).all()
        return total, [_serialize_main(o) for o in objs]

    async def get_with_items(self, change_id: int) -> Optional[dict]:
        main = await self.model.filter(change_id=change_id).first()
        if not main:
            return None
        items = await ProcessChangeItem.filter(change_id=change_id).order_by('item_id').all()
        return {
            'main': _serialize_main(main),
            'items': [_serialize_item(it) for it in items],
        }

    async def create_with_items(self, main_data: dict, items_data: list) -> dict:
        main_obj = await self.model.create(**main_data)
        change_id = main_obj.change_id
        items = []
        for it in items_data:
            it = {**it, 'change_id': change_id}
            item_obj = await ProcessChangeItem.create(**it)
            items.append(_serialize_item(item_obj))
        return {
            'main': _serialize_main(main_obj),
            'items': items,
        }

    async def update_with_items(self, change_id: int, main_data: dict, items_data: list) -> Optional[dict]:
        main_obj = await self.model.filter(change_id=change_id).first()
        if not main_obj:
            return None
        for k, v in main_data.items():
            setattr(main_obj, k, v)
        await main_obj.save()
        # 整体替换明细：先删后增
        await ProcessChangeItem.filter(change_id=change_id).delete()
        items = []
        for it in items_data:
            it = {**it, 'change_id': change_id}
            item_obj = await ProcessChangeItem.create(**it)
            items.append(_serialize_item(item_obj))
        return {
            'main': _serialize_main(main_obj),
            'items': items,
        }

    async def delete_with_items(self, change_id: int) -> bool:
        main_obj = await self.model.filter(change_id=change_id).first()
        if not main_obj:
            return False
        await ProcessChangeItem.filter(change_id=change_id).delete()
        await main_obj.delete()
        return True


class ProcessChangeItemController(
    CRUDBase[ProcessChangeItem, ProcessChangeItemCreate, ProcessChangeItemUpdate]
):
    def __init__(self):
        super().__init__(model=ProcessChangeItem)

    async def list_by_change(self, change_id: int) -> List[dict]:
        items = await ProcessChangeItem.filter(change_id=change_id).order_by('item_id').all()
        return [_serialize_item(it) for it in items]


process_change_main_controller = ProcessChangeMainController()
process_change_item_controller = ProcessChangeItemController()
