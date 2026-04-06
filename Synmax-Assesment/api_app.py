from fastapi import FastAPI, HTTPException, Query
from src.database import get_well_by_api, get_all_well_locations

app = FastAPI(title="Well Data API")


def parse_polygon(polygon: str) -> list[tuple[float, float]]:
    """
    Expected format:
    polygon=lat1,lon1;lat2,lon2;lat3,lon3;lat4,lon4

    Example:
    32.1,-104.5;32.2,-104.4;32.0,-104.2;31.9,-104.4
    """
    try:
        points = []
        pairs = polygon.split(";")

        for pair in pairs:
            lat_str, lon_str = pair.split(",")
            lat = float(lat_str.strip())
            lon = float(lon_str.strip())
            points.append((lat, lon))

        if len(points) < 3:
            raise ValueError("Polygon must have at least 3 points")

        return points

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid polygon format. Use: lat1,lon1;lat2,lon2;lat3,lon3"
        )


def point_on_segment(x: float, y: float, x1: float, y1: float, x2: float, y2: float) -> bool:
    """
    Checks if point (x, y) lies on line segment between (x1, y1) and (x2, y2).
    """
    cross = (y - y1) * (x2 - x1) - (x - x1) * (y2 - y1)
    if abs(cross) > 1e-9:
        return False

    dot = (x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)
    if dot < 0:
        return False

    squared_length = (x2 - x1) ** 2 + (y2 - y1) ** 2
    if dot > squared_length:
        return False

    return True


def point_in_polygon(latitude: float, longitude: float, polygon: list[tuple[float, float]]) -> bool:
    """
    Ray casting algorithm.
    Treat longitude as x and latitude as y.
    """
    x = longitude
    y = latitude
    inside = False
    n = len(polygon)

    for i in range(n):
        y1, x1 = polygon[i]
        y2, x2 = polygon[(i + 1) % n]

        # If point lies exactly on boundary, count it as inside
        if point_on_segment(x, y, x1, y1, x2, y2):
            return True

        intersects = ((y1 > y) != (y2 > y)) and (
            x < (x2 - x1) * (y - y1) / ((y2 - y1) + 1e-12) + x1
        )

        if intersects:
            inside = not inside

    return inside


@app.get("/")
def home():
    return {"message": "Well Data API is running"}


@app.get("/well/{api_number}")
def get_well(api_number: str):
    well = get_well_by_api(api_number)

    if not well:
        raise HTTPException(status_code=404, detail="Well not found")

    return well


@app.get("/wells/search/polygon")
def search_wells_in_polygon(
    polygon: str = Query(
        ...,
        description="Polygon as lat,lon;lat,lon;lat,lon"
    )
):
    polygon_points = parse_polygon(polygon)
    wells = get_all_well_locations()

    matching_apis = []

    for well in wells:
        try:
            lat = float(well["Latitude"])
            lon = float(well["Longitude"])
        except (TypeError, ValueError):
            continue

        if point_in_polygon(lat, lon, polygon_points):
            matching_apis.append(well["API"])

    return {
        "count": len(matching_apis),
        "api_numbers": matching_apis
    }