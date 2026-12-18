"""The calcSun module
This subpackage contains methods for various solar calculations
Methods
----------------------------------------------------------------------------
getJD                       calculate the julian date from a python datetime
                            object
JulianCent                  convert Julian Day to centuries since J2000.0.
calcGeomMeanLongSun         calculate the Geometric Mean Longitude of the Sun
                            (in degrees)
calcGeomMeanAnomalySun      calculate the Geometric Mean Anomaly of the Sun
                            (in degrees)
calcEccentricityEarthOrbit  calculate the eccentricity of earth's orbit
                            (unitless)
calcSunEqOfCenter           calculate the equation of center for the sun
                            (in degrees)
calcSunTrueLong             calculate the true longitude of the sun (in
                            degrees)
calcSunTrueAnomaly          calculate the true anamoly of the sun (in
                            degrees)
calcSunRadVector            calculate the distance to the sun in AU (in
                            degrees)
calcSunApparentLong         calculate the apparent longitude of the sun (in
                            degrees)
calcMeanObliquityOfEcliptic calculate the mean obliquity of the ecliptic (in
                            degrees)
calcObliquityCorrection     calculate the corrected obliquity of the ecliptic
                            (in degrees)
calcSunRtAscension          calculate the right ascension of the sun (in
                            degrees)
calcSunDeclination          calculate the declination of the sun (in degrees)
calcEquationOfTime          calculate the difference between true solar time
                            and mean solar time (output: equation of time in
                            minutes of time)
calcHourAngleSunrise        calculate the hour angle of the sun at sunrise
                            for the latitude (in radians)
calcAzEl                    calculate sun azimuth and zenith angle
calcSolNoonUTC              calculate time of solar noon the given day at the
                            given location on earth (in minutes since 0 UTC)
calcSolNoon                 calculate time of solar noon the given day at the
                            given location on earth (in minutes)
calcSunRiseSetUTC           calculate sunrise/sunset the given day at the
                            given location on earth (in minutes since 0 UTC)
calcSunRiseSet              calculate sunrise/sunset the given day at the
                            given location on earth (in minutes)
calcTerminator              calculate terminator position and solar zenith
                            angle for a given julian date-time within
                            latitude/longitude limits note that for plotting
                            only, basemap has a built-in terminator
--------------------------- -------------------------------------------------
Note
----
Source: http://www.esrl.noaa.gov/gmd/grad/solcalc/
Translated to Python by Sebastien de Larquier
Updated and documented by Danno Peters
"""

import math
import numpy
import datetime



def calcTimeJulianCent( julianDay ):
    """Convert Julian Day to centuries since J2000.0.
    """
    julianCent = (julianDay  - 2451545.0)/36525.0
    return julianCent


def calcGeomMeanLongSun( t ):
    """Calculate the Geometric Mean Longitude of the Sun (in degrees)
    """
    L0 = 280.46646 + t * ( 36000.76983 + t*0.0003032 )
    while L0 > 360.0:
        L0 -= 360.0
    while L0 < 0.0:
        L0 += 360.0
    return L0 # in degrees


def calcGeomMeanAnomalySun( t ):
    """Calculate the Geometric Mean Anomaly of the Sun (in degrees)
    """
    M = 357.52911 + t * ( 35999.05029 - 0.0001537 * t)
    return M # in degrees


def calcEccentricityEarthOrbit( t ):
    """Calculate the eccentricity of earth's orbit (unitless)
    """
    e = 0.016708634 - t * ( 0.000042037 + 0.0000001267 * t)
    return e # unitless


def calcSunEqOfCenter( t ):
    """Calculate the equation of center for the sun (in degrees)
    """
    mrad = numpy.radians(calcGeomMeanAnomalySun(t))
    sinm = numpy.sin(mrad)
    sin2m = numpy.sin(mrad+mrad)
    sin3m = numpy.sin(mrad+mrad+mrad)
    C = sinm * (1.914602 - t * (0.004817 + 0.000014 * t)) + sin2m * (0.019993 - 0.000101 * t) + sin3m * 0.000289
    return C # in degrees


def calcSunTrueLong( t ):
    """Calculate the true longitude of the sun (in degrees)
    """
    l0 = calcGeomMeanLongSun(t)
    c = calcSunEqOfCenter(t)
    O = l0 + c
    return O # in degrees


def calcSunTrueAnomaly( t ):
    """Calculate the true anamoly of the sun (in degrees)
    """
    m = calcGeomMeanAnomalySun(t)
    c = calcSunEqOfCenter(t)
    v = m + c
    return v # in degrees


def calcSunRadVector( t ):
    """Calculate the distance to the sun in AU (in degrees)
    """
    v = calcSunTrueAnomaly(t)
    e = calcEccentricityEarthOrbit(t)
    R = (1.000001018 * (1. - e * e)) / ( 1. + e * numpy.cos( numpy.radians(v) ) )
    return R # n AUs


def calcSunApparentLong( t ):
    """Calculate the apparent longitude of the sun (in degrees)
    """
    o = calcSunTrueLong(t)
    omega = 125.04 - 1934.136 * t
    SunLong = o - 0.00569 - 0.00478 * numpy.sin(numpy.radians(omega))
    return SunLong # in degrees


def calcMeanObliquityOfEcliptic( t ):
    """Calculate the mean obliquity of the ecliptic (in degrees)
    """
    seconds = 21.448 - t*(46.8150 + t*(0.00059 - t*(0.001813)))
    e0 = 23.0 + (26.0 + (seconds/60.0))/60.0
    return e0 # in degrees


def calcObliquityCorrection( t ):
    """Calculate the corrected obliquity of the ecliptic (in degrees)
    """
    e0 = calcMeanObliquityOfEcliptic(t)
    omega = 125.04 - 1934.136 * t
    e = e0 + 0.00256 * numpy.cos(numpy.radians(omega))
    return e # in degrees


def calcSunRtAscension( t ):
    """Calculate the right ascension of the sun (in degrees)
    """
    e = calcObliquityCorrection(t)
    SunLong = calcSunApparentLong(t)
    tananum = ( numpy.cos(numpy.radians(e)) * numpy.sin(numpy.radians(SunLong)) )
    tanadenom = numpy.cos(numpy.radians(SunLong))
    alpha = numpy.degrees(anumpy.arctan2(tananum, tanadenom))
    return alpha # in degrees


def calcSunDeclination( t ):
    """Calculate the declination of the sun (in degrees)
    """
    e = calcObliquityCorrection(t)
    SunLong = calcSunApparentLong(t)
    sint = numpy.sin(numpy.radians(e)) * numpy.sin(numpy.radians(SunLong))
    theta = numpy.degrees(numpy.arcsin(sint))
    return theta # in degrees


def calcEquationOfTime( t ):
    """Calculate the difference between true solar time and mean solar time (output: equation of time in minutes of time)  
    """
    epsilon = calcObliquityCorrection(t)
    l0 = calcGeomMeanLongSun(t)
    e = calcEccentricityEarthOrbit(t)
    m = calcGeomMeanAnomalySun(t)
    y = numpy.tan(numpy.radians(epsilon/2.0))
    y *= y

    sin2l0 = numpy.sin(numpy.radians(2.0 * l0))
    sinm   = numpy.sin(numpy.radians(m))
    cos2l0 = numpy.cos(numpy.radians(2.0 * l0))
    sin4l0 = numpy.sin(numpy.radians(4.0 * l0))
    sin2m  = numpy.sin(numpy.radians(2.0 * m))

    Etime = y * sin2l0 - 2.0 * e * sinm + 4.0 * e * y * sinm * cos2l0 - 0.5 * y * y * sin4l0 - 1.25 * e * e * sin2m
    return numpy.degrees(Etime*4.0) # in minutes of time


def calcHourAngleSunrise( lat, solarDec, solarDepression=0, altitude=0):
    """Calculate the hour angle of the sun at sunrise for the latitude (in radians)
    """
    #solarDepressionRad = numpy.radians(solarDepression+altitudeCorrection(altitude))
    LattitudeRad = numpy.radians(lat)
    solarDecRad = numpy.radians(solarDec)
    #Using standard ISA Lapse Rates
    pressure = 101 #kiloPascal
    temperature = 10 #celcius
    '''if altitude < 11000:
                    temperature = 10.0 - (6.5/1000)*altitude #Celcius
                else if altitude < 20000:
                    temperature = -56.5 #Celcius'''
    atmosphericCorr = (pressure/101)*(283/(273+temperature))
    altCorr = -2.076*numpy.sqrt(altitude)/60 #simple version more complex is below (appear to agree within error)
    HAarg = (numpy.sin(numpy.radians(-0.83*atmosphericCorr+altCorr) - numpy.radians(solarDepression) ) - (numpy.sin(LattitudeRad)*numpy.sin(solarDecRad )) ) / ( numpy.cos(LattitudeRad)*numpy.cos(solarDecRad ) )
    HA = numpy.arccos(HAarg)
    return HA # in radians (for sunset, use -HA)

#assumes earth is round, induces slight errors (+/- 10 sec) for high lattitudes 
def altitudeCorrection(altitude):
        earthRadius = 6378160
        if altitude > 0:
            elevationAngle = earthRadius*numpy.sin(numpy.arccos(earthRadius/(altitude+earthRadius)))
            depressionCorrection = numpy.arccos((elevationAngle)/numpy.sqrt(pow(elevationAngle,2)+pow(earthRadius-(earthRadius*numpy.cos(numpy.arccos(earthRadius/(altitude+earthRadius)))),2)))
            return depressionCorrection
        else:
            return 0

def calcAzEl( t, localtime, latitude, longitude, zone=0, scatteringAngle=0):
    """Calculate sun azimuth and zenith angle
    """
    eqTime = calcEquationOfTime(t)
    theta  = calcSunDeclination(t)

    solarTimeFix = eqTime + 4.0 * longitude - 60.0 * zone
    earthRadVec = calcSunRadVector(t)

    trueSolarTime = localtime + solarTimeFix
    while trueSolarTime > 1440:
        trueSolarTime -= 1440.

    hourAngle = trueSolarTime / 4.0 - 180.0
    if hourAngle < -180.: 
        hourAngle += 360.0

    haRad = numpy.radians(hourAngle)
    csz = numpy.sin(numpy.radians(latitude)) * numpy.sin(numpy.radians(theta)) + numpy.cos(numpy.radians(latitude)) * numpy.cos(numpy.radians(theta)) * numpy.cos(haRad)
    if csz > 1.0: 
        csz = 1.0 
    elif csz < -1.0: 
        csz = -1.0
    zenith = numpy.degrees(numpy.arccos(csz))
    azDenom = numpy.cos(numpy.radians(latitude)) * numpy.sin(numpy.radians(zenith))
    if abs(azDenom) > 0.001: 
        azRad = (( numpy.sin(numpy.radians(latitude)) * numpy.cos(numpy.radians(zenith)) ) - numpy.sin(numpy.radians(theta))) / azDenom
        if abs(azRad) > 1.0: 
            if azRad < 0.: 
                azRad = -1.0 
            else:
                azRad = 1.0
        
        azimuth = 180.0 - numpy.degrees(numpy.arccos(azRad))
        if hourAngle > 0.0: 
            azimuth = -azimuth
    else:
        if latitude > 0.0: 
            azimuth = 180.0 
        else:
            azimuth = 0.0
    if azimuth < 0.0: 
        azimuth += 360.0
    exoatmElevation = 90.0 - zenith

    # Atmospheric Refraction correction
    if exoatmElevation > 85.0: 
        refractionCorrection = 0.0
    else:
        te = numpy.tan(numpy.radians(exoatmElevation))
        if exoatmElevation > 5.0: 
            refractionCorrection = 58.1 / te - 0.07 / (te*te*te) + 0.000086 / (te*te*te*te*te) 
        elif exoatmElevation > -0.575: 
            refractionCorrection = 1735.0 + exoatmElevation * (-518.2 + exoatmElevation * (103.4 + exoatmElevation * (-12.79 + exoatmElevation * 0.711) ) ) 
        else:
            refractionCorrection = -20.774 / te
        refractionCorrection = refractionCorrection / 3600.0

    solarZen = zenith - refractionCorrection - scatteringAngle
    
    return azimuth, solarZen


def calcSolNoonUTC( julianDate2000, longitude ):
    """Calculate time of solar noon the given day at the given location on earth (in minute since 0 UTC)
    """
    tnoon = calcTimeJulianCent(julianDate2000)
    eqTime = calcEquationOfTime(tnoon)
    solNoonUTC = 720.0 - (longitude * 4.) - eqTime # in minutes
    return solNoonUTC


def calcSolNoon( julianDate2000, longitude, timezone, dst ):
    """Calculate time of solar noon the given day at the given location on earth (in minute)
    """
    timeUTC    = calcSolNoonUTC(julianDate2000, longitude)
    newTimeUTC = calcSolNoonUTC(julianDate2000 + timeUTC/1440.0, longitude)
    solNoonLocal = newTimeUTC + (timezone*60.0) # in minutes
    if dst: 
        solNoonLocal += 60.0
    return solNoonLocal


def calcSunRiseSetUTC( julianDate2000, latitude, longitude, altitude=0, twilight="Daylight"):
    """Calculate sunrise/sunset the given day at the given location on earth (in minute since 0 UTC)
    """
    depression = {"Daylight": 0, "Civil": 5.2, "Nautical": 11.2, "Astronomical": 17.2} #using numbers from the US forestry service Alaska

    t = calcTimeJulianCent(julianDate2000)
    eqTime = calcEquationOfTime(t)
    solarDec = calcSunDeclination(t)
    hourAngle = calcHourAngleSunrise(latitude, solarDec, depression[twilight], altitude)
    # Rise time
    delta = longitude + numpy.degrees(hourAngle)
    riseTimeUTC = 720. - (4.0 * delta) - eqTime # in minutes
    # Set time
    delta = longitude + numpy.degrees(-1*hourAngle)
    setTimeUTC = 720. - (4.0 * delta) - eqTime # in minutes
    return riseTimeUTC, setTimeUTC


def calcSunRiseSet( julianDate2000, latitude, longitude, timezone, dst, altitude=0, twilight="Daylight"):
    """Calculate sunrise/sunset the given day at the given location on earth (in minutes)
    """
    rtimeUTC, stimeUTC = calcSunRiseSetUTC(julianDate2000, latitude, longitude, altitude, twilight)
    # calculate local sunrise time (in minutes)
    rnewTimeUTC, snewTimeUTC = calcSunRiseSetUTC(julianDate2000 + rtimeUTC/1440.0, latitude, longitude, altitude, twilight)
    rtimeLocal = rnewTimeUTC + (timezone * 60.0)
    rtimeLocal += 60.0 if dst else 0.0
    if rtimeLocal < 0.0 or rtimeLocal >= 1440.0: 
        jday = julianDate2000
        increment = 1. if rtimeLocal < 0. else -1.
        while rtimeLocal < 0.0 or rtimeLocal >= 1440.0:
            rtimeLocal += increment * 1440.0
            jday -= increment
    # calculate local sunset time (in minutes)
    rnewTimeUTC, snewTimeUTC = calcSunRiseSetUTC(julianDate2000 + stimeUTC/1440.0, latitude, longitude, altitude, twilight)
    stimeLocal = snewTimeUTC + (timezone * 60.0)
    stimeLocal += 60.0 if dst else 0.0
    if stimeLocal < 0.0 or stimeLocal >= 1440.0: 
        jday = julianDate2000
        increment = 1. if stimeLocal < 0. else -1.
        while stimeLocal < 0.0 or stimeLocal >= 1440.0:
            stimeLocal += increment * 1440.0
            jday -= increment
    # return
    if math.isnan(float(rtimeLocal)):
        rtimeLocal = 0
    if math.isnan(float(stimeLocal)):
        stimeLocal = 0
    return rtimeLocal, stimeLocal


def calcTerminator( date, latitudes, longitudes,nlats=50,nlons=50 ):
    """Calculate terminator position and solar zenith angle for a given julian date-time 
    within latitude/longitude limits Note that for plotting only, basemap has a built-in terminator
    """
    julianDate2000 = getJD(date)
    t = calcTimeJulianCent(julianDate2000)
    ut = ( julianDate2000 - (int(julianDate2000 - 0.5) + 0.5) )*1440.
    zen  = numpy.zeros((nlats,nlons))
    lats = numpy.linspace(latitudes[0],  latitudes[1],  num=nlats)
    lons = numpy.linspace(longitudes[0], longitudes[1], num=nlons)
    term = []
    for ilat in range(1,nlats+1):
        for ilon in range(nlons):
            az,el = calcAzEl(t, ut, lats[-ilat], lons[ilon], 0.) 
            zen[-ilat,ilon] = el
        a = (90 - zen[-ilat,:])
        mins = numpy.r_[False, a[1:]*a[:-1] <= 0] | \
            numpy.r_[a[1:]*a[:-1] <= 0, False] 
        zmin = mins & numpy.r_[False, a[1:] < a[:-1]]
        if True in zmin:
            ll = numpy.interp(0, a[zmin][-1::-1], lons[zmin][-1::-1])
            term.append([lats[-ilat], ll])
        zmin = mins & numpy.r_[a[:-1] < a[1:], False]
        if True in zmin:
            ll = numpy.interp(0, a[zmin], lons[zmin])
            term.insert(0, [lats[-ilat], ll])
    return lats, lons, zen, numpy.array(term)


def getJD(date):
    """Calculate the julian date from a python datetime object.
    """

    #January and February count as months 13 and 14 of the previous year (Meeus, Astronomical Algorithms ch. 7)
    year = date.year
    month = date.month
    if month <= 2:
        year -= 1
        month += 12

    A = year//100
    B = 2 - A + A//4
    julianDate2000 = math.floor(365.25*(year + 4716)) + math.floor(30.6001*(month + 1)) + date.day + B - 1524.5
    julianDate2000 = julianDate2000 + date.hour/24.0 + date.minute/1440.0 + date.second/86400.0
    return julianDate2000

def getDate(minPastMidnight, date=datetime.datetime(2000,1,1)):
    """Calculate the python datetime object from a given fractional minutes past midnight and pyhton date time object
    """
    hour =int(numpy.trunc(minPastMidnight/60))
    minute = int(numpy.trunc(minPastMidnight-numpy.trunc(minPastMidnight/60)*60))
    second = int(numpy.trunc(minPastMidnight*60-numpy.trunc(minPastMidnight/60)*3600-numpy.trunc(minPastMidnight-numpy.trunc(minPastMidnight/60)*60)*60))
    date2 = datetime.datetime(date.year,date.month,date.day, hour, minute, second)
    return date2

#######################################################################################################################################################

def sunRise(date, lat, lon, elevation=0, UTCoffset=0, daylightSavings=0):
    Rise, Set = calcSunRiseSet(getJD(date), lat, lon, UTCoffset, daylightSavings, elevation)
    Rise = getDate(Rise, date)
    return Rise

def sunSet(date, lat, lon, elevation=0, UTCoffset=0, daylightSavings=0):
    Rise, Set = calcSunRiseSet(getJD(date), lat, lon, UTCoffset, daylightSavings, elevation)
    Set = getDate(Set, date)
    return Set

def civilRise(date, lat, lon, elevation=0, UTCoffset=0, daylightSavings=0):
    Rise, Set = calcSunRiseSet(getJD(date), lat, lon, UTCoffset, daylightSavings, elevation, 'Civil')
    Rise = getDate(Rise, date)
    return Rise


def civilSet(date, lat, lon, elevation=0, UTCoffset=0, daylightSavings=0):
    Rise, Set = calcSunRiseSet(getJD(date), lat, lon, UTCoffset, daylightSavings, elevation, 'Civil')
    Set = getDate(Set, date)
    return Set

def nauticalRise(date, lat, lon, elevation=0, UTCoffset=0, daylightSavings=0):
    Rise, Set = calcSunRiseSet(getJD(date), lat, lon, UTCoffset, daylightSavings, elevation, 'Nautical')
    Rise = getDate(Rise, date)
    return Rise

def nauticalSet(date, lat, lon, elevation=0, UTCoffset=0, daylightSavings=0):
    Rise, Set = calcSunRiseSet(getJD(date), lat, lon, UTCoffset, daylightSavings, elevation, 'Nautical')
    Set = getDate(Set, date)
    return Set

def astroRise(date, lat, lon, elevation=0, UTCoffset=0, daylightSavings=0):
    Rise, Set = calcSunRiseSet(getJD(date), lat, lon, UTCoffset, daylightSavings, elevation, 'Astronomical')
    Rise = getDate(Rise, date)
    return Rise

def astroSet(date, lat, lon, elevation=0, UTCoffset=0, daylightSavings=0):
    Rise, Set = calcSunRiseSet(getJD(date), lat, lon, UTCoffset, daylightSavings, elevation, 'Astronomical')
    Set = getDate(Set, date)
    return Set

def twilightType(date, lat, lon, elevation=0, UTCoffset=0, daylightSavings=0):
    sun = { 'sunRise': 0,
            'sunSet': 0,
            'civilRise': 0,
            'civilSet': 0,
            'nauticalRise': 0,
            'nauticalSet': 0,
            'astroRise': 0,
            'astroSet': 0}

    sun['sunRise'], sun['sunSet'] = calcSunRiseSet(getJD(date), lat, lon, UTCoffset, daylightSavings, elevation)
    sun['civilRise'], sun['civilSet'] = calcSunRiseSet(getJD(date), lat, lon, UTCoffset, daylightSavings, elevation, 'Civil')
    sun['nauticalRise'], sun['nauticalSet'] = calcSunRiseSet(getJD(date), lat, lon, UTCoffset, daylightSavings, elevation, 'Nautical')
    sun['astroRise'], sun['astroSet'] = calcSunRiseSet(getJD(date), lat, lon, UTCoffset, daylightSavings, elevation, 'Astronomical')
    twilight = ['TST', -1]
    for event in sun:
        sun[event] = getDate(sun[event], date)
    if sun['sunRise'] == sun['sunSet']:
        twilight = ['DAY', 4]
    else:
        if date < sun['astroRise'] and sun['astroRise'] != 0:
            twilight = ['NYT', 0]
        elif date < sun['nauticalRise'] and sun['nauticalRise'] != 0:
            twilight = ['AST', 1]
        elif date < sun['civilRise'] and sun['civilRise'] != 0:
            twilight = ['NAU', 2]
        elif date < sun['sunRise'] and sun['sunRise'] != 0:
            twilight = ['CIV', 3]
        elif date < sun['sunSet'] and sun['sunSet'] != 0:
            twilight = ['DAY', 4]
        elif date < sun['civilSet'] and sun['civilSet'] != 0:
            twilight = ['CIV', 3]
        elif date < sun['nauticalSet'] and sun['nauticalSet'] != 0:
            twilight = ['NAU', 2]
        elif date < sun['astroSet'] and sun['astroSet'] != 0:
            twilight = ['AST', 1]
        else:
            twilight = ['NYT', 0]

    return twilight


def test():
    date = datetime.datetime(2019,8,14)
    lat = 52.1332
    lon = -106.6700
    UTCoffset = -6
    Rise, Set = calcSunRiseSet(getJD(date), lat, lon, UTCoffset, 0, 2000)
    Rise = getDate(Rise, date)
    Set = getDate(Set, date)
    date = datetime.datetime(2019,8,6,6,0,0)
    print(twilightType(date, lat, lon, 0, UTCoffset, 0))
    #Rise = "{HH}:{MM}:{SS}".format( HH=int(numpy.trunc(Rise/60)), MM= int(numpy.trunc(Rise-numpy.trunc(Rise/60)*60)), SS= int(numpy.trunc(Rise*60-numpy.trunc(Rise/60)*3600-numpy.trunc(Rise-numpy.trunc(Rise/60)*60)*60)))
    #Set = "{HH}:{MM}:{SS}".format(HH=int(numpy.trunc(Set/60)), MM= int(numpy.trunc(Set-numpy.trunc(Set/60)*60)), SS= int(numpy.trunc(Set*60-numpy.trunc(Set/60)*3600-numpy.trunc(Set-numpy.trunc(Set/60)*60)*60)))
    print("Date: {date}    Sunrise: {Rise}    Sunset: {Set}".format(Rise=Rise, Set=Set, date=date))
    return

test()