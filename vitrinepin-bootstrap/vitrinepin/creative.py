from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path
from io import BytesIO
from urllib.parse import urlparse
import hashlib
import textwrap
import requests

OUT = Path("data/generated")
OUT.mkdir(parents=True, exist_ok=True)
ALLOWED_IMAGE_HOSTS = ("mlstatic.com", "mercadolivre.com.br", "mercadolibre.com")


def _trusted_image_url(url):
    try:
        parsed = urlparse(url or "")
        host = (parsed.hostname or "").lower().rstrip(".")
    except ValueError:
        return False
    return parsed.scheme == "https" and any(host == domain or host.endswith("." + domain) for domain in ALLOWED_IMAGE_HOSTS)


def _load_product_image(url):
    if not _trusted_image_url(url):
        return None
    try:
        response = requests.get(url, timeout=(5, 15), headers={"User-Agent": "VitrinePin/1.0"})
        response.raise_for_status()
        if len(response.content) > 8 * 1024 * 1024:
            return None
        if not response.headers.get("Content-Type", "").lower().startswith("image/"):
            return None
        image = Image.open(BytesIO(response.content))
        image.load()
        image = ImageOps.exif_transpose(image).convert("RGB")
        image.thumbnail((760, 760))
        return image
    except (requests.RequestException, OSError, ValueError):
        return None


def make_pin(item_id, title, price="", image_url=None):
    img = Image.new("RGB", (1000, 1500), "#f5f1e8")
    draw = ImageDraw.Draw(img)
    try:
        big = ImageFont.truetype("DejaVuSans-Bold.ttf", 58)
        small = ImageFont.truetype("DejaVuSans.ttf", 34)
        label = ImageFont.truetype("DejaVuSans-Bold.ttf", 32)
    except OSError:
        big = small = label = ImageFont.load_default()

    draw.rounded_rectangle((55, 55, 945, 1445), radius=48, fill="white", outline="#d8cfc0", width=5)
    draw.text((105, 105), "VITRINE PIN", fill="#8a5a36", font=label)

    product_image = _load_product_image(image_url)
    if product_image:
        product_image.thumbnail((760, 700))
        x = (1000 - product_image.width) // 2
        img.paste(product_image, (x, 190))
        draw = ImageDraw.Draw(img)
        title_y = 930
    else:
        title_y = 330

    for line in textwrap.wrap(title[:110], width=25)[:4]:
        draw.text((105, title_y), line, fill="#222222", font=big)
        title_y += 78

    if price:
        draw.text((105, 1190), f"Preco consultado: R$ {price}", fill="#555555", font=small)
    draw.text((105, 1320), "Confira detalhes e condicoes", fill="#8a5a36", font=small)

    path = OUT / f"{item_id}.png"
    img.save(path, optimize=True)
    return str(path), hashlib.sha256(path.read_bytes()).hexdigest()
