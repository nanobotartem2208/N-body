import time
from fastapi import APIRouter, HTTPException
from .schemas import OrbitRequest, OrbitResponse, ObserverResponse
from satpass.orbit_calculate import object_coordinates, calculate_topocentric
from satpass.celestrak import CelestrakClient

router = APIRouter()
client = CelestrakClient()

R_EARTH = 6378.1

@router.post("/calculate", response_model=OrbitResponse)
def calculate_manual(data: OrbitRequest):
    X, Y, Z, r, v = object_coordinates(
        mean_motion=data.mean_motion,
        e=data.e,
        i_deg=data.i,
        W_deg=data.W,
        w_deg=data.w,
        M0_deg=data.M0,
        dt=data.dt
    )
    
    return OrbitResponse(
        X=round(X, 2),
        Y=round(Y, 2),
        Z=round(Z, 2),
        altitude_km=round(r - R_EARTH, 2),
        velocity_km_s=round(v, 3)
    )

@router.get("/calculate/{norad_id}", response_model=OrbitResponse)
async def calculate_from_celestrak(norad_id: int):
    try:
        sat_data = await client.get_satellite_by_norad(norad_id)
        if not sat_data:
            raise HTTPException(status_code=404, detail="Спутник не найден")
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Ошибка: {e}")

    X, Y, Z, r, v = object_coordinates(
        mean_motion=sat_data["mean_motion"],
        e=sat_data["eccentricity"],
        i_deg=sat_data["inclination"],
        W_deg=sat_data["raan"],
        w_deg=sat_data["arg_perigee"],
        M0_deg=sat_data["mean_anomaly"],
        dt=0.0
    )

    return OrbitResponse(
        X=round(X, 2),
        Y=round(Y, 2),
        Z=round(Z, 2),
        altitude_km=round(r - R_EARTH, 2),
        velocity_km_s=round(v, 3)
    )
    
    
@router.get("/observer/{norad_id}", response_model=ObserverResponse)
async def get_observer_data(norad_id: int, lat: float, lon: float):
    try:
        sat_data = await client.get_satellite_by_norad(norad_id)
    except Exception as e:
  
        raise HTTPException(status_code=502, detail=f"Ошибка сети при запросе к CelesTrak: {repr(e)}")

  
    if not sat_data:
        raise HTTPException(status_code=404, detail="Спутник с таким NORAD ID не найден")

   
    X, Y, Z, r, v = object_coordinates(
        mean_motion=sat_data["mean_motion"],
        e=sat_data["eccentricity"],
        i_deg=sat_data["inclination"],
        W_deg=sat_data["raan"],
        w_deg=sat_data["arg_perigee"],
        M0_deg=sat_data["mean_anomaly"],
        dt=0.0 
    )

  
    current_time = time.time()
    azimuth, elevation = calculate_topocentric(X, Y, Z, lat, lon, current_time)

    return ObserverResponse(
        name=sat_data["name"],
        altitude_km=round(r - R_EARTH, 2),
        azimuth_deg=round(azimuth, 2),
        elevation_deg=round(elevation, 2),
        is_visible=elevation > 0
    )