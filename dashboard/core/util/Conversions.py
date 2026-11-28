import numpy as np
from math import pow, log, e, nan, inf

def translate_parallax_to_ly(parallax):
    # measuring the parallax is a procedure with quite a big error margin
    # the dataset only tracks it with 2 deicmal points of precision
    # -> we can use this for prettier plots!
    sstd = np.abs(parallax) * 0.1
    parallax = np.random.normal(loc=parallax, scale=sstd)

    pc = 1 / np.abs(parallax)
    d = pc * 3.262
    return d

def estimate_temperature(bv):
    # this is again, very lossy
    # spicing up with randomness
    T_est = ((1 / (0.92 * bv + 1.7)) + (1 / (0.92 * bv + 0.62))) * 4600
    tstd = T_est * 0.05
    T = np.random.normal(T_est, tstd)
    return T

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
