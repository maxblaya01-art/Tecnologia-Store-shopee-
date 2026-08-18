import json, re, requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Android 13) AppleWebKit/537.36 Chrome/120 Safari/537.36"
}

def _walk_json(obj):
    if isinstance(obj, dict):
        yield obj
        for v in obj.values():
            yield from _walk_json(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk_json(v)

def _first_image(value):
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return next((x for x in value if isinstance(x, str)), "")
    if isinstance(value, dict):
        return value.get("url") or value.get("contentUrl") or ""
    return ""

def _format_price(price, currency="BRL"):
    if price is None:
        return ""
    s = str(price).strip()
    if currency.upper() in ("BRL", "R$", "REAL", "REAIS") or currency == "":
        try:
            n = float(s.replace(".", "").replace(",", ".")) if "," in s else float(s)
            return f"R$ {n:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        except Exception:
            return "R$ " + s
    return f"{currency.upper()} {s}"

def extract_product(url):
    r = requests.get(url, headers=HEADERS, timeout=20, allow_redirects=True)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    name = price = image = currency = ""

    # JSON-LD / Schema.org
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            raw = script.string or script.get_text()
            data = json.loads(raw)
            for obj in _walk_json(data):
                typ = obj.get("@type", "")
                types = typ if isinstance(typ, list) else [typ]
                if "Product" in types:
                    name = name or str(obj.get("name", "")).strip()
                    image = image or _first_image(obj.get("image"))
                    offers = obj.get("offers", {})
                    if isinstance(offers, list):
                        offers = offers[0] if offers else {}
                    if isinstance(offers, dict):
                        price = price or str(offers.get("price", "")).strip()
                        currency = currency or str(offers.get("priceCurrency", "")).strip()
                    if obj.get("url"):
                        url = obj["url"]
        except Exception:
            pass

    # Open Graph
    def meta(prop):
        tag = soup.find("meta", attrs={"property": prop}) or soup.find("meta", attrs={"name": prop})
        return (tag.get("content") or "").strip() if tag else ""

    name = name or meta("og:title")
    image = image or meta("og:image")
    currency = currency or meta("product:price:currency")
    price = price or meta("product:price:amount")

    # HTML fallbacks
    if not name and soup.title:
        name = soup.title.get_text(" ", strip=True)
    if not image:
        img = soup.find("img")
        if img and img.get("src"):
            image = urljoin(url, img["src"])

    image = urljoin(url, image) if image else ""

    if price:
        price = _format_price(price, currency or "BRL")

    return {"name": name, "price": price, "image": image, "url": url}
