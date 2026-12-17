from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from app.config import REPORT_DIR
from app.routes.analysis import ANALYSES
from app.services.report_generator import generate_report

router = APIRouter()
@router.get("/reports/{analysis_id}")
def report(analysis_id: str):
    payload = ANALYSES.get(analysis_id)
    if not payload: raise HTTPException(404, "Analysis not found. Reports are available while this backend session is running.")
    pdf = generate_report(payload)
    (REPORT_DIR / f"visionguard-{analysis_id}.pdf").write_bytes(pdf)
    return Response(pdf, media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="visionguard-{analysis_id[:8]}.pdf"'})

