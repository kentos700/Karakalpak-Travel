from urllib.parse import quote_plus


def build_google_maps_link(latitude: float | None, longitude: float | None, query: str | None = None) -> str | None:
    if latitude is not None and longitude is not None:
        return f"https://www.google.com/maps?q={latitude},{longitude}"
    if query:
        return f"https://www.google.com/maps/search/?api=1&query={quote_plus(query)}"
    return None
