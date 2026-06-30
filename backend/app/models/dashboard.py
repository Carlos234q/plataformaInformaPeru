from typing import List, Optional

from sqlmodel import Field, Relationship, SQLModel


class Dashboard(SQLModel, table=True):
    """Configuración de un dashboard Power BI."""

    id: str = Field(
        primary_key=True,
        max_length=50,
        description="Clave del dashboard (ej. 'icaDashboard', 'huancayo')",
    )
    title: str = Field(max_length=255)
    url: str = Field(max_length=2048, description="URL pública de Power BI")
    disable_downloads: bool = Field(
        default=True, description="Si True, nadie puede descargar desde este dashboard"
    )

    periods: List["DashboardPeriod"] = Relationship(back_populates="dashboard")


class DashboardPeriod(SQLModel, table=True):
    """Periodo de descarga asociado a un dashboard."""

    __tablename__ = "dashboardperiod"

    id: Optional[int] = Field(default=None, primary_key=True)
    dashboard_id: str = Field(
        foreign_key="dashboard.id",
        max_length=50,
        description="Dashboard al que pertenece este periodo",
    )
    period: str = Field(
        max_length=10, description="Identificador del periodo (ej. '202512')"
    )
    download_link: Optional[str] = Field(
        default=None,
        max_length=2048,
        description="Enlace MEGA u otro para descargar el archivo de este periodo",
    )

    dashboard: Optional[Dashboard] = Relationship(back_populates="periods")
