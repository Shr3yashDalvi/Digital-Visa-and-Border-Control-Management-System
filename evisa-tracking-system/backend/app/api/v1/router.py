"""
Combines all v1 route modules into one router.
"""

from fastapi import APIRouter

from app.api.v1.routes import (
    admin,
    auth,
    documents,
    entry_exit,
    notifications,
    officer,
    traveller,
    visa,
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Auth"])
api_router.include_router(visa.router, prefix="/visa", tags=["Visa"])
api_router.include_router(documents.router, prefix="/documents", tags=["Documents"])
api_router.include_router(entry_exit.router, prefix="/entry-exit", tags=["Entry/Exit"])
api_router.include_router(traveller.router, prefix="/traveller", tags=["Traveller"])
api_router.include_router(admin.router, prefix="/admin", tags=["Admin"])
api_router.include_router(officer.router, prefix="/officer", tags=["Officer"])
api_router.include_router(
    notifications.router,
    prefix="/notifications",
    tags=["Notifications"],
)
