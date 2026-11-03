import numpy as np
from math import pow, log, e, nan

def translate_parallax_to_ly(parallax):
    pc = 1 / parallax
    d = pc * 3.262
    return d

STELLAR_LOOKUP = {
    # Main Sequence Stars (V)
    "O5V": -4.0, "B0V": -4.0, "B5V": -1.2, "A0V": +0.6, "A5V": +1.9,
    "F0V": +2.7, "F5V": +3.5, "G0V": +4.4, "G2V": +4.8, "G5V": +5.1,
    "K0V": +5.9, "K5V": +7.4, "M0V": +8.8, "M5V": +12.3,

    # Giant Stars (III)
    "G0III": +1.0, "G8III": +0.8, "K0III": +0.7, "K5III": +0.2, "M0III": -0.4,

    # Supergiants (Ib / Ia)
    "O5I": -6.5, "B0I": -6.5, "A0I": -6.2, "F0I": -5.0, "G0I": -4.5, "K0I": -4.5, "M0I": -4.5
}

#TODO may be wrong
def estimate_parallax(vmag, spectral_type):
    if spectral_type not in STELLAR_LOOKUP: ##TODO put in DF?
        raise ValueError(f"Spectral type '{spectral_type}' not found in lookup")

    absolute_mag = STELLAR_LOOKUP[spectral_type]

    # 2. Apply the distance modulus equation: m - M = 5 * log10(d) - 5
    # Rearranged to solve for d: d = 10^((m - M + 5) / 5)
    exponent = (vmag - absolute_mag + 5) / 5
    distance_pc = 10 ** exponent

    return distance_pc

def estimate_temperature(bv):
    return ((1 / (0.92 * bv + 1.7)) + (1 / (0.92 * bv + 0.62))) * 4600

def estimate_radius(bv, vmag):
    sigma = 5.670374419e-8
    T = estimate_temperature(bv)
    radii = np.sqrt(vmag / (4 * np.pi * sigma * (T ** 4))) * 10**4
    return np.nan_to_num(radii, nan=0.1)

## UBV

def translate_bv_to_rgbhex(bv):
    T = estimate_temperature(bv)

    rRaw = [1. if t < 6600 else 1.29 * pow(t / 100, -0.13) for t in T]
    gRaw = [0.39 * log(t / 100, e) -0.63 if t < 6600 else 1.13 * pow(t / 100, -0.07) for t in T]
    bRaw = [0. if t < 1900 else 0.54 * log(t / 100 - 10, e) - 1.2 if t < 6600 else 1. for t in T]

    r = np.clip(rRaw, 0., 1.) * 255
    g = np.clip(gRaw, 0., 1.) * 255
    b = np.clip(bRaw, 0., 1.) * 255

    ra, ga, ba = np.nan_to_num(np.asarray(r)), np.nan_to_num(np.asarray(g)), np.nan_to_num(np.asarray(b))
    return np.asarray(['#%02x%02x%02x' % (int(ra[i]), int(ga[i]), int(ba[i])) for i in range(ra.size)])

## RA / DEC Deg

def translate_time_to_deg(hours, minutes, seconds):
    return (hours + minutes / 60 + seconds / 3600) * 15

## Cartesian Coordinates
def galactic_to_cartesian(ra, dec, r):
    ra_rad = np.radians(ra)
    dec_rad = np.radians(dec)

    x = r * np.cos(dec_rad) * np.cos(ra_rad)
    y = r * np.cos(dec_rad) * np.sin(ra_rad)
    z = r * np.sin(dec_rad)
    return x, y, z
