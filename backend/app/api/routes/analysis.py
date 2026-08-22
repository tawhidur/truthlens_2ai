import os
import mimetypes
import uuid

import aiofiles
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response

from app.api.routes.auth import require_admin

from app.core.config import settings
from app.models.schemas import (
    AnalysisListItem,
    AnalysisStatus,
    AskRequest,
    AskResponse,
    DashboardStats,
    UploadResponse,
)
from app.services.analysis_service import (
    answer_forensic_question,
    create_analysis,
    detect_media_type,
    get_admin_stats,
    get_dashboard_stats,
    get_file_path,
    get_report,
    get_status,
    list_analyses,
)
from app.services.pdf_service import generate_pdf_report

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.get("", response_model=list[AnalysisListItem])
async def get_analyses(limit: int = 50):
    return list_analyses(limit=limit)


@router.get("/stats/dashboard", response_model=DashboardStats)
async def dashboard_stats():
    return get_dashboard_stats()


@router.get("/stats/admin")
async def admin_stats(admin: dict = Depends(require_admin)):
    return get_admin_stats()


@router.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    content = await file.read()
    size_mb = len(content) / (1024 * 1024)
    if size_mb > settings.max_upload_size_mb:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds {settings.max_upload_size_mb}MB limit",
        )

    media_type = detect_media_type(file.filename, file.content_type)
    os.makedirs(settings.upload_dir, exist_ok=True)

    analysis_id = str(uuid.uuid4())
    final_path = os.path.join(settings.upload_dir, f"{analysis_id}_{file.filename}")

    async with aiofiles.open(final_path, "wb") as f:
        await f.write(content)

    create_analysis(
        analysis_id=analysis_id,
        file_name=file.filename,
        file_path=final_path,
        file_size=len(content),
        media_type=media_type,
    )

    return UploadResponse(analysisId=analysis_id, status=AnalysisStatus.QUEUED)


@router.get("/{analysis_id}/status", response_model=UploadResponse)
async def get_analysis_status(analysis_id: str):
    result = get_status(analysis_id)
    if not result:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return result


@router.get("/{analysis_id}/report")
async def get_analysis_report(analysis_id: str):
    report = get_report(analysis_id)
    if report:
        return report

    status = get_status(analysis_id)
    if not status:
        raise HTTPException(status_code=404, detail="Analysis not found")

    raise HTTPException(
        status_code=404,
        detail=f"Report not ready — status is {status.status.value}",
    )


@router.get("/{analysis_id}/media")
async def get_analysis_media(analysis_id: str):
    file_path = get_file_path(analysis_id)
    if not file_path:
        raise HTTPException(status_code=404, detail="Media not found")

    media_type, _ = mimetypes.guess_type(file_path)
    return FileResponse(file_path, media_type=media_type or "application/octet-stream")


@router.get("/{analysis_id}/pdf")
async def download_pdf(analysis_id: str):
    report = get_report(analysis_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    pdf_bytes = generate_pdf_report(report)
    filename = f"truthlens-{report.verificationId}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/{analysis_id}/ask", response_model=AskResponse)
async def ask_assistant(analysis_id: str, body: AskRequest):
    report = get_report(analysis_id)
    if not report:
        raise HTTPException(status_code=404, detail="Analysis not found")

    answer = answer_forensic_question(body.question, report)
    return AskResponse(answer=answer)
