from fastapi import APIRouter
from pydantic import BaseModel



router = APIRouter(prefix = '/health', tags = [ 'health' ])



class HealthPingResponse(BaseModel):
  ok: bool



@router.get('/ping', response_model = HealthPingResponse)
async def ping() -> HealthPingResponse:
  return HealthPingResponse(ok = True)
