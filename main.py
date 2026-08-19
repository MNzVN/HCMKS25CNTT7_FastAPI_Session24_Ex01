from fastapi import FastAPI
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.middleware.cors import CORSMiddleware

ROLE_PERMISSIONS = {
    "ADMIN": [
        "/api/v1/salary/modify",
        "/api/v1/system/settings",
        "/api/v1/profile"
    ],
    "HR": [
        "/api/v1/salary/modify",
        "/api/v1/profile"
    ],
    "STAFF": [
        "/api/v1/profile"
    ]
}

class RBACMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request, call_next):

        # Các API cần bảo vệ
        protected_routes = [
            "/api/v1/salary/modify",
            "/api/v1/system/settings",
            "/api/v1/profile"
        ]

        path = request.url.path

        # Nếu không phải route cần bảo vệ
        # thì cho request đi tiếp
        if path not in protected_routes:
            return await call_next(request)

        # Lấy role từ Header
        role = request.headers.get("X-User-Role")

        # Không có role
        if role is None:
            return JSONResponse(
                status_code=403,
                content={
                    "error": "Permission Denied"
                }
            )

        # Chuẩn hóa role
        role = role.upper()

        # Kiểm tra role có tồn tại không
        if role not in ROLE_PERMISSIONS:
            return JSONResponse(
                status_code=403,
                content={
                    "error": "Permission Denied"
                }
            )

        # Kiểm tra role có quyền truy cập endpoint không
        if path not in ROLE_PERMISSIONS[role]:
            return JSONResponse(
                status_code=403,
                content={
                    "error": "Permission Denied"
                }
            )

        # Có quyền -> cho request đi tiếp
        response = await call_next(request)

        return response

app = FastAPI(
    title="MegaMart ERP API",
    description="RBAC + Custom Middleware + CORS"
)

app.add_middleware(
    CORSMiddleware,

    # Chỉ cho phép Frontend chính thức
    allow_origins=[
        "https://internal.megamart.com"
    ],

    # Chỉ cho phép GET và POST
    allow_methods=[
        "GET",
        "POST"
    ],

    # Chỉ cho phép các Header yêu cầu
    allow_headers=[
        "Content-Type",
        "X-User-Role"
    ]
)

app.add_middleware(RBACMiddleware)

@app.get("/api/v1/salary/modify")
def modify_salary():

    return {
        "message": "Salary modification page",
        "permission": "ADMIN or HR"
    }


@app.get("/api/v1/system/settings")
def system_settings():

    return {
        "message": "System settings",
        "permission": "ADMIN only"
    }


@app.get("/api/v1/profile")
def profile():

    return {
        "message": "Personal profile",
        "permission": "ADMIN, HR or STAFF"
    }

@app.get("/")
def root():

    return {
        "message": "MegaMart ERP API is running"
    }