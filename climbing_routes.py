"""List all boulder problems at the Lausanne-Beaulieu climbing gym.

The /blocs/liste page is fully server-rendered: every route is a `.route-item`
element whose info lives in `data-*` attributes, so a single GET + parse is enough.
"""

import requests
from bs4 import BeautifulSoup

LIST_URL = "https://climbingroute.app/fr/salles/lausanne-beaulieu/blocs/liste"


def get_routes(url=LIST_URL):
    """Return every boulder problem currently set, as a list of dicts."""
    page = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
    page.raise_for_status()
    soup = BeautifulSoup(page.text, "html.parser")

    # colour id -> colour name, from the "Couleur" filter dropdown
    colors = {o["value"]: o.get_text(strip=True) for o in soup.select("#filter-color option")}

    routes = []
    for item in soup.select(".route-item"):
        link = item.parent                        # the <a data-route="..."> wrapping the item
        details = item.select_one(".route-details")
        holds_img = item.select_one(".me-1 img")  # hold colour picture, src like /svg/1/f1f1f1
        routes.append({
            "id": link["data-route"],
            "url": requests.compat.urljoin(url, link["href"]),
            "grade": item["data-grade"],          # e.g. "Jaune"
            "color": colors.get(item["data-color"], item["data-color"]),
            "color_code": holds_img["src"].rsplit("/", 1)[-1] if holds_img else "",  # e.g. "f1f1f1"
            "sector": item["data-sector"],        # e.g. "z-bloc-4"
            "setter": details.find(string=True).strip(),   # e.g. "KRINER Etienne"
            "setter_id": item["data-route-setter"],
            "set_on": item["data-date"],          # e.g. "2026-12-23"
            "location": list(details.select_one("span.small").stripped_strings)[-1],
        })
    return routes


if __name__ == "__main__":
    all_routes = get_routes()
    print(f"{len(all_routes)} routes\n")
    for route in all_routes[:5]:
        print(route)