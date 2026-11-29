from pydantic import BaseModel

class OrbitRequest(BaseModel):
    mean_motion: float
    e: float
    i: float
    W: float
    w: float
    M0: float
    dt: float = 0.0

class OrbitResponse(BaseModel):
    X: float
    Y: float
    Z: float
    altitude_km: float
    velocity_km_s: float
    
class ObserverResponse(BaseModel):
    name: str
    altitude_km: float
    azimuth_deg: float  # 0  Север, 90  Восток
    elevation_deg: float # 0  горизонт, 90  зенит
    is_visible: bool     