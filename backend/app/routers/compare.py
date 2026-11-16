"""Read-only comparison views that span several runs (not tied to one history id)."""

from fastapi import APIRouter

from app.services import common_denominator_service as svc

router = APIRouter(prefix="/api/compare")


@router.get("/common-denominator")
def get_common_denominator():
    """Hallucination analysis on the common denominator S (A, B, C-Acc, C-Acc+Vote). Counts and rates only."""
    return svc.common_denominator()
