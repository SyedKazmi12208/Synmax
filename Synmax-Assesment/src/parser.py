from bs4 import BeautifulSoup
import re


EXPECTED_COLUMNS = [
    "API",
    "Operator",
    "Status",
    "Well_Type",
    "Work_Type",
    "Directional_Status",
    "Multi_Lateral",
    "Mineral_Owner",
    "Surface_Owner",
    "Surface_Location",
    "GL_Elevation",
    "KB_Elevation",
    "DF_Elevation",
    "Completion",
    "Potash_Waiver",
    "Spud_Date",
    "Last_Inspection",
    "TVD",
    "Latitude",
    "Longitude",
    "CRS",
]


def clean_text(value: str) -> str:
    if not value:
        return ""
    value = value.replace("\xa0", " ")
    value = re.sub(r"\s+", " ", value).strip()
    return value


def empty_row(api: str) -> dict:
    row = {col: "" for col in EXPECTED_COLUMNS}
    row["API"] = api
    return row


def get_text_by_id_suffix(soup: BeautifulSoup, suffix: str) -> str:
    tag = soup.find(id=re.compile(rf"{re.escape(suffix)}$"))
    if not tag:
        return ""
    return clean_text(tag.get_text(" ", strip=True))


def get_text_by_label(soup: BeautifulSoup, label_text: str) -> str:
    label = soup.find("label", string=re.compile(rf"^{re.escape(label_text)}\s*$", re.I))
    if not label:
        return ""

    next_span = label.find_next("span")
    if not next_span:
        return ""

    return clean_text(next_span.get_text(" ", strip=True))


def first_non_empty(*values: str) -> str:
    for value in values:
        if clean_text(value):
            return clean_text(value)
    return ""


def parse_lat_long(value: str) -> tuple[str, str, str]:
    value = clean_text(value)
    if not value:
        return "", "", ""

    match = re.match(
        r"^\s*([-+]?\d+(?:\.\d+)?)\s*,\s*([-+]?\d+(?:\.\d+)?)\s*(.*)$",
        value
    )
    if not match:
        return "", "", ""

    latitude = clean_text(match.group(1))
    longitude = clean_text(match.group(2))
    crs = clean_text(match.group(3))

    return latitude, longitude, crs


def parse_well_data(html: str, api: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    row = empty_row(api)

    api_heading = get_text_by_id_suffix(soup, "lblApi")
    if api_heading:
        api_match = re.search(r"\b\d{2}-\d{3}-\d{5}\b", api_heading)
        if api_match:
            row["API"] = api_match.group(0)

    row["Operator"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblOperator"),
        get_text_by_label(soup, "Operator:")
    )

    row["Status"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblStatus"),
        get_text_by_label(soup, "Status:")
    )

    row["Well_Type"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblWellType"),
        get_text_by_label(soup, "Well Type:")
    )

    row["Work_Type"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblWorkType"),
        get_text_by_label(soup, "Work Type:")
    )

    row["Directional_Status"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblDirection"),
        get_text_by_id_suffix(soup, "lblDirectionalStatus"),
        get_text_by_label(soup, "Direction:"),
        get_text_by_label(soup, "Directional Status:")
    )

    row["Multi_Lateral"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblMultiLateral"),
        get_text_by_label(soup, "Multi-Lateral:")
    )

    row["Mineral_Owner"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblMineralOwner"),
        get_text_by_label(soup, "Mineral Owner:")
    )

    row["Surface_Owner"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblSurfaceOwner"),
        get_text_by_label(soup, "Surface Owner:")
    )

    row["Surface_Location"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblLocation"),
        get_text_by_id_suffix(soup, "lblSurfaceLocation"),
        get_text_by_label(soup, "Surface Location:")
    )

    coordinates = first_non_empty(
        get_text_by_id_suffix(soup, "lblCoordinates"),
        get_text_by_label(soup, "Lat/Long:")
    )

    latitude, longitude, crs = parse_lat_long(coordinates)
    row["Latitude"] = latitude
    row["Longitude"] = longitude
    row["CRS"] = crs

    row["GL_Elevation"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblGLElevation"),
        get_text_by_label(soup, "GL Elevation:")
    )

    row["KB_Elevation"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblKBElevation"),
        get_text_by_label(soup, "KB Elevation:")
    )

    row["DF_Elevation"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblDFElevation"),
        get_text_by_label(soup, "DF Elevation:")
    )

    row["Completion"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblCompletions"),
        get_text_by_label(soup, "Sing/Mult Compl:")
    )

    row["Potash_Waiver"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblPotashWaiver"),
        get_text_by_label(soup, "Potash Waiver:")
    )

    row["Spud_Date"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblSpud"),
        get_text_by_id_suffix(soup, "lblSpudDate"),
        get_text_by_label(soup, "Spud:")
    )

    row["Last_Inspection"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblLastInspection"),
        get_text_by_label(soup, "Last Inspection:")
    )

    row["TVD"] = first_non_empty(
        get_text_by_id_suffix(soup, "lblTrueVerticalDepth"),
        get_text_by_id_suffix(soup, "lblTVD"),
        get_text_by_label(soup, "True Vertical Depth:")
    )

    return row