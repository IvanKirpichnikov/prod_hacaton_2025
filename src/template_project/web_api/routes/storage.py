from io import BytesIO

from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Depends, UploadFile, status
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
from uuid_utils.compat import uuid7

from template_project.application.common.file_storage import FileStorage

security = HTTPBearer()
router = APIRouter(route_class=DishkaRoute, tags=["Storage"], dependencies=[Depends(security)])


@router.post("/storage/upload_file")
async def upload_file(
    file: UploadFile,
    file_storage: FromDishka[FileStorage],
) -> JSONResponse:
    path = str(uuid7())
    file_content = await file.read()
    file_io = BytesIO(file_content)
    await file_storage.upload(path=path, image=file_io)
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={"path": path},
    )
