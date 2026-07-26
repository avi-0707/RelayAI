from fastapi import APIRouter, HTTPException, Depends, status, Response, Request
from pydantic import BaseModel, EmailStr
from typing import Optional
from app.core.config import settings
from app.core.security import create_access_token, get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

@router.post("/login")
async def login(req: LoginRequest, response: Response):
    # Verify against Admin RC1 credentials
    if req.email != settings.ADMIN_EMAIL or req.password != settings.ADMIN_PASSWORD:
        raise HTTPException(status_code=401, detail="Invalid admin credentials")
    
    token_data = {"sub": req.email, "role": "admin"}
    access_token = create_access_token(token_data)

    # Set HttpOnly secure cookie
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        secure=True, # Note: Needs HTTPS in production, but localhost allows it typically
        samesite="lax",
        max_age=86400 # 24 hours
    )

    return {
        "status": "success",
        "user": {
            "email": req.email,
            "role": "admin"
        }
    }

@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie(
        key="access_token",
        httponly=True,
        secure=True,
        samesite="lax"
    )
    return {"status": "success", "message": "Logged out"}

@router.get("/me")
async def get_me(user: dict = Depends(get_current_user)):
    return {
        "email": user.get("sub"),
        "role": user.get("role"),
        "business_id": "biz_demo_101",
        "permissions": ["all"]
    }
