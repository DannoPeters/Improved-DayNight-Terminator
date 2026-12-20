# Copyright (C) SuperDARN Canada, University of Saskatchewan
# Authors: Marina Schmidt and Danno Peters

#Sources
	# From the Ground Up 29th Ed
	# Aviation Formulary V1.49


'''Cordinate Transformation'''
import math
import numbers

#WGS84 ellipsoid
SEMI_MAJOR = 6378137.0 #meters
FLATTENING = 1/298.257223563
SEMI_MINOR = SEMI_MAJOR*(1 - FLATTENING)

ELEVATION_NAMES = ['ele', 'elev', 'elevation', 'alt', 'altitude', 'height']
UNIT_NAMES = ['unit', 'quantity', 'quant', 'measure', 'measurement', 'denomination', 'denom']


class Coord:
	'''Coord
		A latitude/longitude pair with an optional elevation

	Inputs:	lat, lon - decimal degrees (int/float), or DMS as a list or tuple [deg, min, sec]
			zone - UTM zone, marks numeric lat/lon as UTM easting/northing
			elevation (or ele, elev, alt, altitude, height) - elevation
			unit (or quantity, measure, ...) - unit of the elevation, defaults to meters

	Attributes:	format - 'decDeg', 'UTM', 'DMSlist' or 'DMStuple'
				elev - elevation in meters (0 if not given)
	'''
	def __init__(self, lat, lon, **kwargs):
		if type(lat) is not type(lon) and not (isinstance(lat, numbers.Real) and isinstance(lon, numbers.Real)):
			raise TypeError("lat and lon must be the same kind of value, got {} and {}".format(type(lat).__name__, type(lon).__name__))
		self.lat = lat
		self.lon = lon

		if isinstance(lat, numbers.Real):
			self.format = 'UTM' if 'zone' in kwargs else 'decDeg'
		elif isinstance(lat, list):
			self.format = 'DMSlist'
		elif isinstance(lat, tuple):
			self.format = 'DMStuple'
		else:
			raise TypeError("unsupported coordinate type {}".format(type(lat).__name__))

		unit = next((kwargs[name] for name in UNIT_NAMES if name in kwargs), 'm')
		elevation = next((kwargs[name] for name in ELEVATION_NAMES if name in kwargs), 0)
		self.elev = distConv(elevation, unit)


'''radialDistance
		Finds the GPS cordinate of a new point, given an initial location, radial, and distance
		Uses the great circle method found in From the Ground Up 29th Ed

	Inputs:	lat1 - iniital lattitude, decimal degrees
			lon1 - initial longitude, decimal degrees
			radial - radial direction of new point relitive to true noth, decimal degrees
			dist - distance to new point
			unit - unit of dist (see distConv)

	Output:	lat2 - final lattitude, decinal degrees
			lon2 - final longitude, decimal degrees, wrapped into -180 to 180
'''
def radialDistance(lat1, lon1, radial, dist, unit):
	dist = distConv(dist, unit)
	radial = math.radians(radial)
	lat3 = math.radians(lat1) #Current lat point converted to radians
	lon3 = math.radians(lon1) #Current long point converted to radians

	#step along the path in sections, using the ellipsoid radius at the start of each section
	sectionLength = 45000
	sections = int(dist/sectionLength)
	lastSection = dist%sectionLength

	for step in [sectionLength]*sections + [lastSection]:
		earthRadius = elipRadius(lat3)
		lat2 = math.asin( math.sin(lat3)*math.cos(step/earthRadius) + math.cos(lat3)*math.sin(step/earthRadius)*math.cos(radial))
		lon2 = lon3 + math.atan2(math.sin(radial)*math.sin(step/earthRadius)*math.cos(lat3), math.cos(step/earthRadius)-math.sin(lat3)*math.sin(lat2))
		#the course changes along a great circle (and flips after passing a pole), so carry the final
		#course at the new point into the next section: the reverse of the course from the new point back
		radial = math.atan2(math.sin(lon3 - lon2)*math.cos(lat3),
							math.cos(lat2)*math.sin(lat3) - math.sin(lat2)*math.cos(lat3)*math.cos(lon3 - lon2)) + math.pi
		lat3 = lat2
		lon3 = lon2

	return math.degrees(lat3), (math.degrees(lon3) + 540) % 360 - 180


def elipRadius(latitude, longitude=None):
	'''elipRadius
		Geocentric radius of the WGS84 ellipsoid (meters) at a latitude given in radians
		longitude is unused (the ellipsoid is symmetric about the axis), kept for older callers
	'''
	a2cos = SEMI_MAJOR**2*math.cos(latitude)
	b2sin = SEMI_MINOR**2*math.sin(latitude)
	acos = SEMI_MAJOR*math.cos(latitude)
	bsin = SEMI_MINOR*math.sin(latitude)
	return math.sqrt((a2cos**2 + b2sin**2)/(acos**2 + bsin**2))


'''distConv
		Converts a distance to meters

	Inputs:	dist - distance to convert
			unit - unit of dist: ft, in, m, km, cm, mi, yd or nm (nautical miles), or a spelled out variation
				   ("'" is feet and '"' is inches)

	Output:	distance in meters
	Raises ValueError for an unknown or empty unit
'''
def distConv(dist, unit):

	unitDict = {'ft': ['foot', 'ft', 'feet', "'"],
					'in': ['in', 'inch', 'inches', '"'],
					'm':['m', 'meter', 'meters', 'metre', 'metres'],
					'km': ['km', 'kilometer', 'kilometers', 'kilometre', 'kilometres', 'kilo'],
					'cm': ['centimeter', 'centimeters', 'cent', 'cm'],
					'mi':['mi', 'mile', 'miles'],
					'yd': ['yd', 'yard', 'yards'],
					'nm': ['nm', 'nmi', 'nautical mile', 'nautical miles']}

	unitConv = {"km": 1000, "m": 1, "cm": 1/100, "mi": 1609.344, "yd": 0.9144, "ft": 0.3048, "in": 0.0254, 'nm': 1852}

	name = str(unit).strip().lower()
	for label in unitDict:
		if name in unitDict[label]:
			return unitConv[label]*dist
	raise ValueError("unknown distance unit {!r}".format(unit))


'''deg2DMS
		Converts decimal degree coordinates to degrees, minutes and seconds

	Inputs:	lat - lattitude, decimal degrees
			lon - longitude, decimal degrees

	Output:	lat2, lon2 - dictionaries with 'sign' (1 or -1), 'degree', 'minute' and 'second'
			(degree and minute are whole numbers, second is fractional, all non-negative)
'''
def deg2DMS(lat, lon):
	def toDMS(value):
		sign = -1 if value < 0 else 1
		totalSeconds = abs(value)*3600
		degree, remainder = divmod(totalSeconds, 3600)
		minute, second = divmod(remainder, 60)
		return {'sign': sign, 'degree': int(degree), 'minute': int(minute), 'second': second}

	return toDMS(lat), toDMS(lon)


if __name__ == "__main__":
	print(radialDistance(52.142556, -106.616329, 88, 3233, 'km'))
