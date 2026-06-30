from typing import List, Optional

from pydantic import BaseModel


class DashboardConfig(BaseModel):
    """Configuración del dashboard Power BI del usuario autenticado."""

    dashboard_type: str
    url: str
    title: str
    disable_downloads: bool = True
    periods: List[str] = []
    # Usuarios que pueden ver el botón de descarga
    allow_download_for: List[str] = []
    # Links de descarga indexados por periodo
    download_links: dict = {}
