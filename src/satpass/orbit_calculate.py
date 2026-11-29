import math as mt

M_EARTH = 5.9722e24
G = 6.67430e-11
GM = (M_EARTH * G) / 1e9
R_EARTH = 6378.1

def object_coordinates(
    mean_motion: float,
    e: float,
    i_deg: float,
    W_deg: float,
    w_deg: float,
    M0_deg: float,
    dt: float = 0.0
) -> tuple[float, float, float, float, float]:
    """
    вычисляет координаты и скорость спутника (X, Y, Z (км), r (км), v (км/с))
    """
    i_rad = mt.radians(i_deg)
    W_rad = mt.radians(W_deg)
    w_rad = mt.radians(w_deg)
    M0_rad = mt.radians(M0_deg)

    n = mean_motion * 2 * mt.pi / 86400
    a = (GM / n**2) ** (1/3)

    M_rad = (M0_rad + n * dt) % (2 * mt.pi)

    E_rad = M_rad
    for _ in range(50):
        f_val = E_rad - e * mt.sin(E_rad) - M_rad
        f_prime = 1.0 - e * mt.cos(E_rad)
        delta = f_val / f_prime
        E_rad -= delta
        if abs(delta) < 1e-12:
            break

    sin_nu = (mt.sqrt(1 - e**2) * mt.sin(E_rad)) / (1 - e * mt.cos(E_rad))
    cos_nu = (mt.cos(E_rad) - e) / (1 - e * mt.cos(E_rad))
    nu = mt.atan2(sin_nu, cos_nu)

    r = a * (1 - e * mt.cos(E_rad))
    v = mt.sqrt(GM * (2/r - 1/a))

    u = w_rad + nu

    X = r * (mt.cos(W_rad) * mt.cos(u) - mt.sin(W_rad) * mt.sin(u) * mt.cos(i_rad))
    Y = r * (mt.sin(W_rad) * mt.cos(u) + mt.cos(W_rad) * mt.sin(u) * mt.cos(i_rad))
    Z = r * (mt.sin(u) * mt.sin(i_rad))

    return X, Y, Z, r, v

def calculate_topocentric(X, Y, Z, lat_deg, lon_deg, dt_utc):
    """
    Переводит ECI в Азимут и Угол места.
    dt_utc - текущее время в секундах .
    """
    import math
    from datetime import datetime, timezone
    
    J2000 = 2451545.0

    jd = (dt_utc / 86400.0) + 2440587.5 
    T = (jd - J2000) / 36525.0
    gmst_deg = 280.46061837 + 360.98564736629 * (jd - J2000) + 0.000387933 * T**2
    gmst_rad = math.radians(gmst_deg % 360)


    X_ecef = X * math.cos(gmst_rad) + Y * math.sin(gmst_rad)
    Y_ecef = -X * math.sin(gmst_rad) + Y * math.cos(gmst_rad)
    Z_ecef = Z
    
  
    lat_rad = math.radians(lat_deg)
    lon_rad = math.radians(lon_deg)
    
    R_earth = 6378.1
    obs_x = R_earth * math.cos(lat_rad) * math.cos(lon_rad)
    obs_y = R_earth * math.cos(lat_rad) * math.sin(lon_rad)
    obs_z = R_earth * math.sin(lat_rad)
    
    dx = X_ecef - obs_x
    dy = Y_ecef - obs_y
    dz = Z_ecef - obs_z
    
   
    east = -math.sin(lon_rad) * dx + math.cos(lon_rad) * dy
    north = -math.sin(lat_rad) * math.cos(lon_rad) * dx - math.sin(lat_rad) * math.sin(lon_rad) * dy + math.cos(lat_rad) * dz
    up = math.cos(lat_rad) * math.cos(lon_rad) * dx + math.cos(lat_rad) * math.sin(lon_rad) * dy + math.sin(lat_rad) * dz
    
   
    azimuth = math.degrees(math.atan2(east, north))
    if azimuth < 0:
        azimuth += 360
        
    elevation = math.degrees(math.atan2(up, math.sqrt(east**2 + north**2)))
    
    return azimuth, elevation