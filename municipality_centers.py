"""Town-center coordinates for Camarines Sur, used to place venue pins on the map."""

import random

# Middle of Camarines Sur, used when a municipality is not in the table.
DEFAULT_CENTER = (13.67, 123.33)

MUNICIPALITY_CENTERS = {
    "Baao": (13.4580, 123.3607),
    "Balatan": (13.3166, 123.2333),
    "Bato": (13.3572, 123.3677),
    "Bombon": (13.6865, 123.1998),
    "Buhi": (13.4342, 123.5165),
    "Bula": (13.4702, 123.2801),
    "Cabusao": (13.7259, 123.1134),
    "Calabanga": (13.7083, 123.2167),
    "Camaligan": (13.6206, 123.1636),
    "Canaman": (13.6475, 123.1705),
    "Caramoan": (13.7703, 123.8630),
    "Del Gallego": (13.9217, 122.5959),
    "Gainza": (13.6130, 123.1310),
    "Garchitorena": (13.8823, 123.6987),
    "Goa": (13.6998, 123.4899),
    "Iriga City": (13.4222, 123.4129),
    "Lagonoy": (13.7378, 123.5210),
    "Libmanan": (13.6938, 123.0620),
    "Lupi": (13.7894, 122.9090),
    "Magarao": (13.6601, 123.1800),
    "Milaor": (13.5969, 123.1805),
    "Minalabac": (13.5708, 123.1851),
    "Nabua": (13.4075, 123.3733),
    "Naga City": (13.6240, 123.1850),
    "Ocampo": (13.5635, 123.3724),
    "Pamplona": (13.5920, 123.0826),
    "Pasacao": (13.5096, 123.0441),
    "Pili": (13.5543, 123.2747),
    "Presentacion": (13.7105, 123.7439),
    "Ragay": (13.8200, 122.7911),
    "Sagñay": (13.6050, 123.5179),
    "San Fernando": (13.5640, 123.1436),
    "San Jose": (13.7034, 123.5169),
    "Sipocot": (13.7673, 122.9756),
    "Siruma": (14.0221, 123.2596),
    "Tigaon": (13.6331, 123.4947),
    "Tinambac": (13.8188, 123.3266),
}


def pin_for(municipality):
    """Latitude and longitude for a venue pin in the given municipality.

    Uses the town center, nudged by a few hundred meters so venues in the
    same town do not sit exactly on top of each other.
    """
    lat, lon = MUNICIPALITY_CENTERS.get(municipality, DEFAULT_CENTER)
    return (
        lat + random.uniform(-0.004, 0.004),
        lon + random.uniform(-0.004, 0.004),
    )