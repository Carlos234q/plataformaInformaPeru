from sqlmodel import Session, select

from app.core.security import get_password_hash
from app.models import Dashboard, DashboardPeriod, Role, User


# ──────────────────────────────────────────────────────────────────────────────
# Datos de dashboards — la única fuente de verdad es esta función.
# Para añadir nuevos dashboards o periodos en el futuro, agrega aquí y
# reinicia el backend (los registros inexistentes se insertan; los
# existentes NO se sobreescriben para proteger ediciones manuales).
# ──────────────────────────────────────────────────────────────────────────────

_DASHBOARDS_SEED = [
    {
        "id": "_default",
        "title": "Dashboard General",
        "url": "https://app.powerbi.com/view?r=eyJrIjoiOWRmNmVjYzktMThmNy00ZmM5LWEwNDUtYTNkZTk3YjkzZGFkIiwidCI6IjM1OWVmNTQ2LTA4YjMtNGVlMi1iNWQ2LWVjMDNkMTQwOTQyYSIsImMiOjR9",
        "disable_downloads": True,
        "periods": [],
    },
    {
        "id": "huancayo",
        "title": "Dashboard Huancayo",
        "url": "https://app.powerbi.com/view?r=eyJrIjoiMjAwYTk2ZGEtZmI5YS00YjU0LThkMzAtZTU5NDYyNTJmMWQxIiwidCI6IjM1OWVmNTQ2LTA4YjMtNGVlMi1iNWQ2LWVjMDNkMTQwOTQyYSIsImMiOjR9",
        "disable_downloads": True,
        "periods": [],
    },
    {
        "id": "proempresa",
        "title": "Dashboard Proempresa",
        "url": "https://app.powerbi.com/view?r=eyJrIjoiZjdjNDg1YWUtYzEwMi00ZGM2LTgzZTgtYmI3YzU3YjIxNGQ1IiwidCI6IjM1OWVmNTQ2LTA4YjMtNGVlMi1iNWQ2LWVjMDNkMTQwOTQyYSIsImMiOjR9",
        "disable_downloads": True,
        "periods": [],
    },
    {
        "id": "indicadores2026",
        "title": "Dashboard Indicadores",
        "url": "https://app.powerbi.com/view?r=eyJrIjoiNDE4Yjc1M2EtY2RlOS00ZWZhLWJlMzctYmZkYWIzNjY5MTVlIiwidCI6IjM1OWVmNTQ2LTA4YjMtNGVlMi1iNWQ2LWVjMDNkMTQwOTQyYSIsImMiOjR9",
        "disable_downloads": True,
        "periods": [],
    },
    {
        "id": "maynas2025",
        "title": "Dashboard Maynas",
        "url": "https://app.powerbi.com/view?r=eyJrIjoiN2YxM2U4ZDgtNGM4Yi00Mjg5LWJiM2UtODIwMWEwZjRlMjUwIiwidCI6IjM1OWVmNTQ2LTA4YjMtNGVlMi1iNWQ2LWVjMDNkMTQwOTQyYSIsImMiOjR9",
        "disable_downloads": False,
        "periods": [
            {"period": "202502", "download_link": None},
            {"period": "202503", "download_link": None},
            {"period": "202504", "download_link": None},
            {"period": "202505", "download_link": None},
            {"period": "202506", "download_link": None},
            {"period": "202507", "download_link": None},
        ],
    },
    {
        "id": "icaDashboard",
        "title": "Dashboard ICA",
        "url": "https://app.powerbi.com/view?r=eyJrIjoiYmY5ZmQyZWItY2RjNi00Zjg5LWJlNmEtN2YxMDk2M2RiOWZiIiwidCI6IjM1OWVmNTQ2LTA4YjMtNGVlMi1iNWQ2LWVjMDNkMTQwOTQyYSIsImMiOjR9",
        "disable_downloads": False,
        "periods": [
            {
                "period": "202512",
                "download_link": "https://mega.nz/file/iIwHRAhT#Fz1T3_jpAi6R_cJ6Zva-ScS2XWybxvoJIhTn-khtTP0",
            },
            {
                "period": "202601",
                "download_link": "https://mega.nz/file/6ZYViAyY#9ND_J2LfrHYhNlWFe4YbF4TxjJUsBoRNB9Zim-6dEus",
            },
            {
                "period": "202602",
                "download_link": "https://mega.nz/file/LAR3UZgR#Vyqv3H_L_03HRODP4_sOtSqA4moDasEwSmH-_79JoY0",
            },
            {
                "period": "202603",
                "download_link": "https://mega.nz/file/eAp2lCCI#YnawZMLBQdSsjfhMLUbTS0wFMkmbo3F_vZjVA-sfVG0",
            },
        ],
    },
    {
        "id": "icaUserDashboard",
        "title": "Dashboard ICA Usuario",
        "url": "https://app.powerbi.com/view?r=eyJrIjoiZjQ5ZDEyY2ItYjQyNC00N2E3LTk2NGYtYTcyMWUyOGFjNDYyIiwidCI6IjM1OWVmNTQ2LTA4YjMtNGVlMi1iNWQ2LWVjMDNkMTQwOTQyYSIsImMiOjR9",
        "disable_downloads": True,
        "periods": [],
    },
]


_USERS_SEED = [
    # ── Administrador ──────────────────────────────────────────────────────
    {
        "username": "admin",
        "email": "admin@informaperu.local",
        "full_name": "Administrador",
        "password": "Admin123!",
        "roles": ["ADMIN"],
        "dashboard_type": None,
    },
    # ── Huancayo ───────────────────────────────────────────────────────────
    {
        "username": "huancayo2025",
        "email": "huancayo2025@informaperu.local",
        "full_name": "InformaPeru Huancayo",
        "password": "$$huancayo2025$$",
        "roles": ["CLIENT"],
        "dashboard_type": "huancayo",
    },
    {
        "username": "huancayo.2025",
        "email": "huancayo.2025@informaperu.local",
        "full_name": "InformaPeru Huancayo",
        "password": "$huancayo$2025!",
        "roles": ["CLIENT"],
        "dashboard_type": "huancayo",
    },
    # ── Proempresa ─────────────────────────────────────────────────────────
    {
        "username": "proempresa2025",
        "email": "proempresa2025@informaperu.local",
        "full_name": "InformaPeru Proempresa",
        "password": "$proempresa.2025$",
        "roles": ["CLIENT"],
        "dashboard_type": "proempresa",
    },
    # ── Maynas ─────────────────────────────────────────────────────────────
    {
        "username": "maynas2025",
        "email": "maynas2025@informaperu.local",
        "full_name": "InformaPeru Maynas",
        "password": "Reina2025$$",
        "roles": ["CLIENT"],
        "dashboard_type": "maynas2025",
    },
    # ── Indicadores ────────────────────────────────────────────────────────
    {
        "username": "indicadores2026",
        "email": "indicadores2026@informaperu.local",
        "full_name": "InformaPeru",
        "password": "index.2026.01",
        "roles": ["CLIENT"],
        "dashboard_type": "indicadores2026",
    },
    # ── ICA Caja (dos usuarios, mismo dashboard) ───────────────────────────
    {
        "username": "Usuarioica",
        "email": "usuarioica@informaperu.local",
        "full_name": "InformaPeru ICA",
        "password": "Ica2026$$.",
        "roles": ["CLIENT"],
        "dashboard_type": "icaDashboard",
    },
    {
        "username": "Usuario.ica",
        "email": "usuario.ica@informaperu.local",
        "full_name": "InformaPeru ICA",
        "password": "CajaIca2026$$.",
        "roles": ["CLIENT"],
        "dashboard_type": "icaDashboard",
    },
    # ── ICA Usuario ────────────────────────────────────────────────────────
    {
        "username": "Userica",
        "email": "userica@informaperu.local",
        "full_name": "InformaPeru ICA",
        "password": "Ica2026$$",
        "roles": ["CLIENT"],
        "dashboard_type": "icaUserDashboard",
    },
]


# ──────────────────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────────────────

def _get_or_create_role(session: Session, name: str, description: str | None = None) -> Role:
    role = session.exec(select(Role).where(Role.name == name)).first()
    if role:
        return role
    role = Role(name=name, description=description)
    session.add(role)
    session.commit()
    session.refresh(role)
    return role


def _seed_dashboards(session: Session) -> None:
    """Inserta dashboards y sus periodos si no existen todavía."""
    for dash_data in _DASHBOARDS_SEED:
        existing = session.get(Dashboard, dash_data["id"])
        if not existing:
            dashboard = Dashboard(
                id=dash_data["id"],
                title=dash_data["title"],
                url=dash_data["url"],
                disable_downloads=dash_data["disable_downloads"],
            )
            session.add(dashboard)
            session.flush()  # necesario para que el FK esté disponible

            for p in dash_data.get("periods", []):
                period = DashboardPeriod(
                    dashboard_id=dash_data["id"],
                    period=p["period"],
                    download_link=p.get("download_link"),
                )
                session.add(period)

    session.commit()


def _seed_users(session: Session) -> None:
    """Inserta usuarios si no existen todavía."""
    for user_data in _USERS_SEED:
        existing = session.exec(
            select(User).where(User.username == user_data["username"])
        ).first()

        if existing:
            # Actualizar dashboard_type si fue cambiado
            if user_data["dashboard_type"] and existing.dashboard_type != user_data["dashboard_type"]:
                existing.dashboard_type = user_data["dashboard_type"]
                session.add(existing)
            continue

        roles = [
            _get_or_create_role(
                session,
                role_name,
                "Administrador del sistema" if role_name == "ADMIN" else "Cliente",
            )
            for role_name in user_data["roles"]
        ]

        user = User(
            username=user_data["username"],
            email=user_data["email"],
            full_name=user_data["full_name"],
            hashed_password=get_password_hash(user_data["password"]),
            dashboard_type=user_data["dashboard_type"],
            roles=roles,
        )
        session.add(user)

    session.commit()


def seed_default_user(session: Session) -> None:
    """Punto de entrada llamado desde session.py al iniciar la app."""
    _seed_dashboards(session)
    _seed_users(session)
