# astro_calc.py

import swisseph as swe
from math import floor
from datetime import datetime
import pytz

ZODIAC = [
    'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
    'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
]

PLANETS = {
    'Sun': swe.SUN,
    'Moon': swe.MOON,
    'Mercury': swe.MERCURY,
    'Venus': swe.VENUS,
    'Mars': swe.MARS,
    'Jupiter': swe.JUPITER,
    'Saturn': swe.SATURN,
    'Rahu': swe.MEAN_NODE
}

VIMSHOTTARI_ORDER = ['Ketu','Venus','Sun','Moon','Mars','Rahu','Jupiter','Saturn','Mercury']
VIMSHOTTARI_YEARS = {
    'Ketu':7,'Venus':20,'Sun':6,'Moon':10,'Mars':7,
    'Rahu':18,'Jupiter':16,'Saturn':19,'Mercury':17
}

NAKSHATRA_SIZE = 13.3333333


def to_julian_day(year, month, day, hour, minute, second):
    ut = hour + minute/60 + second/3600
    return swe.julday(year, month, day, ut)


def normalize_deg(d):
    d = d % 360
    return d if d >= 0 else d + 360


def calc_planetary_longitudes(jd):
    data = {}
    for name, planet in PLANETS.items():
        lon = swe.calc_ut(jd, planet)[0][0]
        data[name] = normalize_deg(lon)
    return data


def calc_ascendant(jd, lat, lon):
    cusps, ascmc = swe.houses(jd, lat, lon)
    return normalize_deg(ascmc[0])


def long_to_sign(lon):
    return ZODIAC[int(lon // 30)]


def house_from_asc(asc, lon):
    diff = normalize_deg(lon - asc)
    return int(diff // 30) + 1


def is_manglik(asc_lon, moon_lon, mars_lon):
    crit = {1,2,4,7,8,12}
    result = {}
    h_asc = house_from_asc(asc_lon, mars_lon)
    h_moon = house_from_asc(moon_lon, mars_lon)

    result["mars_house_from_asc"] = h_asc
    result["mars_house_from_moon"] = h_moon
    result["manglik_from_asc"] = h_asc in crit
    result["manglik_from_moon"] = h_moon in crit
    return result


def compute_vimshottari_mahadasha(moon_lon, birth_jd, now_jd=None):
    if now_jd is None:
        now = datetime.utcnow()
        now_jd = swe.julday(now.year, now.month, now.day, now.hour + now.minute/60)

    nak_index = int(moon_lon // NAKSHATRA_SIZE)
    pos = (moon_lon % NAKSHATRA_SIZE) / NAKSHATRA_SIZE

    start_planet = VIMSHOTTARI_ORDER[nak_index]
    total = VIMSHOTTARI_YEARS[start_planet]

    remaining_start = (1 - pos) * total
    elapsed_years = (now_jd - birth_jd) / 365.25
    pointer = remaining_start + elapsed_years

    seq = VIMSHOTTARI_ORDER[nak_index:] + VIMSHOTTARI_ORDER[:nak_index]

    for p in seq:
        dur = VIMSHOTTARI_YEARS[p]
        if pointer < dur:
            return {
                "current_mahadasha": p,
                "years_into_current": pointer,
                "years_remaining": dur - pointer,
                "start_planet": start_planet
            }
        pointer -= dur

    return {
        "current_mahadasha": start_planet,
        "years_into_current": 0,
        "years_remaining": total,
        "start_planet": start_planet
    }


def compute_full_chart(y, m, d, hh, mm, ss, lat, lon):
    jd = to_julian_day(y, m, d, hh, mm, ss)

    longs = calc_planetary_longitudes(jd)
    asc = calc_ascendant(jd, lat, lon)

    houses = {}
    for p, v in longs.items():
        houses[p] = house_from_asc(asc, v)

    moon_sign = long_to_sign(longs['Moon'])
    moon_pos = longs['Moon'] % 30

    return {
        "jd": jd,
        "planet_longitudes": longs,
        "ascendant": asc,
        "houses": houses,
        "moon_sign": moon_sign,
        "moon_pos": moon_pos
    }
