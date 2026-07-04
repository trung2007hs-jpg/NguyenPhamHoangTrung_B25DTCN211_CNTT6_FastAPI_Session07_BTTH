from fastapi import FastAPI, status, Request, HTTPException
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, Any
from fastapi.responses import JSONResponse

app = FastAPI()

promo_codes_db = {
    "SUMMER25": {"code": "SUMMER25", "discount_rate": 0.15, "max_budget": 50000000, "is_active": True},
    "WELCOME50": {"code": "WELCOME50", "discount_rate": 0.50, "max_budget": 10000000, "is_active": False}
}

class PromoInternal(BaseModel):
    code: str
    discount_rate: float
    max_budget: int = Field(gt=0) 
    is_active: bool

class PromoPublic(BaseModel):
    code: str
    discount_rate: float
    
class EnvelopeResponse(BaseModel):
    statusCode: int
    data: Optional[Any] = None
    error: Optional[str] = None
    message: str
    timestamp: str
    path: str

def create_envelope_response(request: Request, status_code: int, message: str, data = None, error = None):
    return EnvelopeResponse(
        statusCode=status_code,
        message=message,
        data=data,
        error=error,
        timestamp=datetime.now().isoformat(),
        path=request.url.path
    )

@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    response = create_envelope_response(
        request=request, 
        status_code=exc.status_code, 
        message="Fail!", 
        error=exc.detail
    )
    return JSONResponse(
        content=response.model_dump(),
        status_code=response.statusCode
    )

@app.get("/promos/{code}")
def get_promo_by_code(code: str, request: Request):
    clean_code = code.strip().upper()
    if clean_code not in promo_codes_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Mã giảm giá không tồn tại"
        )
    promo = promo_codes_db[clean_code]
    if not promo["is_active"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Mã giảm giá đã hết hạn sử dụng")
    public_data = PromoPublic(code=promo["code"], discount_rate=promo["discount_rate"])
    return create_envelope_response(
        request=request,
        status_code=status.HTTP_200_OK,
        message="Success!",
        data=public_data.model_dump()
    )