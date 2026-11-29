import httpx
import asyncio
import time as t
from typing import List, Dict, Optional

class CelestrakClient:
    BASE_URL = "https://celestrak.org/NORAD/elements/gp.php"

    def __init__(self, cache_ttl: int = 7200):
        self.cache_ttl = cache_ttl
        self._cached_data: Optional[List[Dict]] = None
        self._last_fetch_time: float = 0.0
        self._lock = asyncio.Lock()

    async def fetch_group(self, group: str = "stations") -> List[Dict]:
        current_time = t.time()

        if self._cached_data is not None and (current_time - self._last_fetch_time) < self.cache_ttl:
            return self._cached_data

        async with self._lock:
            current_time = t.time()
            if self._cached_data is not None and (current_time - self._last_fetch_time) < self.cache_ttl:
                return self._cached_data

            url = f"{self.BASE_URL}?GROUP={group}&FORMAT=json"
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.get(
                        url, 
                        headers={"User-Agent": "SatPass-API/1.0 (student-project)"},
                        timeout=15.0 
                    )
                    response.raise_for_status()
                    data = response.json()

                self._cached_data = data
                self._last_fetch_time = current_time
                return data

            except Exception as e:
                if self._cached_data is not None:
                    return self._cached_data
                raise e

    def parse_omm(self, raw_json: List[Dict]) -> List[Dict]:
        satellites = []
        for item in raw_json:
            sat = {
                "name": item.get("OBJECT_NAME"),
                "norad_id": int(item["NORAD_CAT_ID"]),
                "mean_motion": float(item["MEAN_MOTION"]),
                "eccentricity": float(item["ECCENTRICITY"]),
                "inclination": float(item["INCLINATION"]),
                "raan": float(item["RA_OF_ASC_NODE"]),
                "arg_perigee": float(item["ARG_OF_PERICENTER"]),
                "mean_anomaly": float(item["MEAN_ANOMALY"]),
                "epoch": item.get("EPOCH"),
            }
            satellites.append(sat)
        return satellites

    async def get_satellite_by_norad(self, norad_id: int) -> Optional[Dict]:
        data = await self.fetch_group()
        for sat in self.parse_omm(data):
            if sat["norad_id"] == norad_id:
                return sat
        return None