import io
import json
import urllib.request

from PIL import Image

URL = "https://pointercrate.com/api/v2/demons/listed/"

FALLBACK = [
    (-1, 1, "GRIEF", "icedcave", "?", None, None),
    (-2, 2, "Artemis 13", "Mvngo", "?", None, None),
    (-3, 3, "Society", "Neomarbilan", "?", None, None),
    (-4, 4, "Thinking Space II", "CairoX", "?", None, None),
]


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "GD-Planner/1.0"})
    response = urllib.request.urlopen(request, timeout=8)
    return response.read()


def fetch_demons():
    demons = []
    after = 0
    while len(demons) < 150:
        data = json.loads(download(URL + "?limit=100&after=" + str(after)))
        if len(data) == 0:
            break
        demons = demons + data
        after = data[-1]["position"]

    result = []
    for d in demons[:150]:
        result.append((d["id"], d["position"], d["name"], d["publisher"]["name"],
                       d["verifier"]["name"], d.get("thumbnail"), d.get("video")))
    return result


def fetch_image(url, size):
    image = Image.open(io.BytesIO(download(url)))
    return image.convert("RGB").resize(size)
