from pathlib import Path

from fastapi import APIRouter, Request, status
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import SessionDep
from app.core.exceptions import BusinessException
from app.core.responses import build_success_response
from app.repositories.records import RecordRepository
from app.schemas.common import ApiResponse
from app.schemas.domain import GeneratedDocumentRead
from app.services.serializers import document_to_schema

router = APIRouter(prefix="/documents", tags=["documents"])


async def require_document(session: AsyncSession, document_id: str):
    record = await RecordRepository(session).get_document(document_id)
    if record is None:
        raise BusinessException(
            code="DOCUMENT_NOT_FOUND",
            message="生成文档不存在",
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return record


@router.get(
    "/{document_id}",
    response_model=ApiResponse[GeneratedDocumentRead],
    summary="文档元信息",
)
async def get_document(
    document_id: str,
    request: Request,
    session: SessionDep,
) -> ApiResponse[GeneratedDocumentRead]:
    record = await require_document(session, document_id)
    return build_success_response(request, document_to_schema(record))


@router.get("/{document_id}/download", summary="下载 Word 报告")
async def download_document(
    document_id: str,
    session: SessionDep,
) -> FileResponse:
    record = await require_document(session, document_id)
    path = Path(record.path)
    if not path.is_file():
        raise BusinessException(
            code="DOCUMENT_FILE_MISSING",
            message="文档文件不存在，请重新执行任务生成",
            status_code=status.HTTP_410_GONE,
        )
    return FileResponse(
        path,
        filename=record.filename,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
