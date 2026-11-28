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