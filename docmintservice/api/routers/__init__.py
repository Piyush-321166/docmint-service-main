from . import user_routes
from . import auth_routes
from . import business_routes
from . import document_routes
from . import folder_routes
from .search_routes import router as search_router


def include_all_routers(app):
    app.include_router(user_routes.router)
    app.include_router(auth_routes.router)
    app.include_router(business_routes.router)
    app.include_router(document_routes.router)
    app.include_router(folder_routes.router)
    app.include_router(search_router)
