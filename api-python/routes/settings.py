from fastapi import APIRouter, HTTPException

from settings_service import SettingsValidationError, persist_settings, read_current_settings


router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("")
@router.get("/")
def get_settings():
    return read_current_settings()


@router.post("")
@router.post("/")
def save_settings(payload: dict | None = None):
    try:
        return persist_settings(payload or {})
    except SettingsValidationError as exc:
        raise HTTPException(
            status_code=400,
            detail={"error": str(exc), "code": "INVALID_DOCUMENT", "status": 400},
        ) from exc
