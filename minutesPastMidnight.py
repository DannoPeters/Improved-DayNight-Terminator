"""Compatibility module: the solar calculations now live in superdarn_calcSun

This file used to be an older copy of superdarn_calcSun that had drifted from it
(twilight angles 0.8 degrees too deep, different argument orders). Everything is
re-exported from superdarn_calcSun; the functions whose signatures differed keep
their old argument order and the old `type` keyword here.
New code should import superdarn_calcSun directly.
"""
from superdarn_calcSun import *
import superdarn_calcSun as _calcSun


def calcHourAngleSunrise( lat, solarDec, altitude=0, solarDepression=0 ):
    """Calculate the hour angle of the sun at sunrise for the latitude (in radians)
    Old argument order (altitude before solarDepression)
    """
    return _calcSun.calcHourAngleSunrise(lat, solarDec, solarDepression, altitude)


def calcSunRiseSetUTC( julianDate2000, latitude, longitude, altitude=0, type="Daylight"):
    """Calculate sunrise/sunset the given day at the given location on earth (in minute since 0 UTC)
    """
    return _calcSun.calcSunRiseSetUTC(julianDate2000, latitude, longitude, altitude, type)


def calcSunRiseSet( julianDate2000, latitude, longitude, timezone, dst, altitude=0, type="Daylight"):
    """Calculate sunrise/sunset the given day at the given location on earth (in minutes)
    """
    return _calcSun.calcSunRiseSet(julianDate2000, latitude, longitude, timezone, dst, altitude, type)


if __name__ == "__main__":
    import datetime
    date = datetime.datetime(2019,6,24)
    Rise, Set = calcSunRiseSet(getJD(date), +52.16, -106.54, -6, 0, 0)
    print("Date: {date}    Sunrise: {Rise}    Sunset: {Set}".format(Rise=getDate(Rise, date), Set=getDate(Set, date), date=date))
