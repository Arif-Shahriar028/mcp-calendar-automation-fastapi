from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import RedirectResponse
from app.services.google_auth import GoogleAuthService
from app.schemas.calendar import AuthResponse, TokenResponse

router = APIRouter(prefix="/auth", tags=["authentication"])
auth_service = GoogleAuthService()

@router.get("/login", response_model=AuthResponse)
async def login():
    try:
        authorization_url = auth_service.get_authorization_url()
        return AuthResponse(authorization_url=authorization_url)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate authorization URL: {str(e)}")

@router.get("/callback")
async def auth_callback(code: str = Query(...)):
    try:
        token_data = auth_service.exchange_code_for_token(code)
        return {
            "message": "Authentication successful",
            "token_info": {
                "access_token": token_data.get("token"),
                "expires_in": 3600  # Google tokens typically expire in 1 hour
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to exchange code for token: {str(e)}")

@router.get("/status")
async def auth_status():
    try:
        creds = auth_service.get_credentials()
        if creds and creds.valid:
            return {"authenticated": True, "message": "Valid credentials found"}
        else:
            return {"authenticated": False, "message": "No valid credentials found"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to check auth status: {str(e)}")