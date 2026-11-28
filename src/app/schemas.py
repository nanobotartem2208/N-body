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