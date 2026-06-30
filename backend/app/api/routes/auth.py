from datetime import timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from app.api.deps import get_current_active_user, get_db
from app.core.config import get_settings
from app.core.security import create_access_token
from app.models import Dashboard
from app.schemas import (
    DashboardConfig,
    LoginRequest,
    Token,
    UserRead,
)
from app.services import user_service

router = APIRouter()
settings = get_settings()


# ──────────────────────────────────────────────────────────────────────────────
# Endpoints
# ──────────────────────────────────────────────────────────────────────────────

@router.post("/login", response_model=Token, summary="Autentica un usuario")
def login(
    credentials: LoginRequest,
    session: Session = Depends(get_db),
) -> Token:
    user = user_service.authenticate_user(
        session, credentials.username, credentials.password
    )

    expires_delta = timedelta(minutes=settings.jwt_access_token_expire_minutes)
    access_token = create_access_token(
        {"sub": user.username}, expires_delta=expires_delta
    )
    return Token(
        access_token=access_token,
        expires_in=int(expires_delta.total_seconds()),
    )


@router.get(
    "/me",
    response_model=UserRead,
    summary="Obtiene la información del usuario autenticado",
)
def read_current_user(
    current_user=Depends(get_current_active_user),
) -> UserRead:
    return current_user


@router.get(
    "/dashboard-config",
    response_model=DashboardConfig,
    summary="Devuelve la configuración del dashboard Power BI del usuario autenticado",
)
def get_dashboard_config(
    current_user=Depends(get_current_active_user),
    session: Session = Depends(get_db),
) -> DashboardConfig:
    """
    Consulta la base de datos para obtener la URL de Power BI, periodos
    y links de descarga del dashboard asignado al usuario autenticado.
    """
    dashboard_type: Optional[str] = getattr(current_user, "dashboard_type", None)

    # Intentar el dashboard del usuario; si no existe, usar el default
    dashboard: Optional[Dashboard] = None
    if dashboard_type:
        dashboard = session.get(Dashboard, dashboard_type)

    if not dashboard:
        dashboard = session.get(Dashboard, "_default")

    if not dashboard:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No se encontró configuración de dashboard para este usuario.",
        )

    # Leer periodos y links de la relación en BD
    periods = [p.period for p in dashboard.periods]
    download_links = {
        p.period: p.download_link
        for p in dashboard.periods
        if p.download_link
    }

    # disable_downloads viene de la tabla Dashboard (editable en BD)
    return DashboardConfig(
        dashboard_type=dashboard.id,
        url=dashboard.url,
        title=dashboard.title,
        disable_downloads=dashboard.disable_downloads,
        periods=periods if not dashboard.disable_downloads else [],
        allow_download_for=[],
        download_links=download_links if not dashboard.disable_downloads else {},
    )
