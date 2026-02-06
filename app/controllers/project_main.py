from typing import Optional

from app.core.crud import CRUDBase
from app.models.project_main import ProjectMain
from app.schemas.project_main import ProjectMainCreate, ProjectMainUpdate


class ProjectMainController(CRUDBase[ProjectMain, ProjectMainCreate, ProjectMainUpdate]):
    def __init__(self):
        super().__init__(model=ProjectMain)

    async def get_by_project_number(self, project_number: str) -> Optional["ProjectMain"]:
        return await self.model.filter(project_number=project_number).first()


project_main_controller = ProjectMainController()