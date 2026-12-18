"""Panel gracza SkyCraft: kto jest zalogowany i czy serwer świata odpowiada.

Ustawienia (zmienne środowiskowe):
  WORLD_SERVER_URL  adres serwera świata, np. http://10.2.2.4:8085 (brak = offline)
  APP_VERSION       numer wersji pokazywany na stronie (domyślnie 1)
Nazwę zalogowanej osoby dopisuje App Service w nagłówku X-MS-CLIENT-PRINCIPAL-NAME
(Easy Auth); bez logowania nagłówka nie ma.
"""
import os
import socket
import urllib.error
import urllib.request
from html import escape

from flask import Flask, request

app = Flask(__name__)

TIMEOUT_S = 2

PAGE = """<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Panel gracza SkyCraft</title>
<style>
:root {{ --ink: #14130f; --lede: #4a4635; --rule: #d3ccbe; --paper: #f2efe9; --sky: #dde6f2;
  --accent: #1d4ed8; --ok: #166534; --err: #b91c1c; }}
body {{ margin: 0; background: var(--paper); color: var(--lede);
  font-family: system-ui, -apple-system, "Segoe UI", sans-serif; }}
header {{ background: var(--sky); border-bottom: 3px solid var(--accent); padding: 1.5rem 1rem; }}
h1 {{ max-width: 40rem; margin: 0 auto; font-size: 1.6rem; color: var(--ink); }}
main {{ max-width: 40rem; margin: 1.5rem auto; padding: 0 1rem; display: grid; gap: 1rem; }}
.card {{ background: #fff; border: 1px solid var(--rule); border-left: 4px solid var(--accent);
  border-radius: 6px; padding: 1rem 1.25rem; }}
.card strong {{ color: var(--ink); }}
.card small {{ color: var(--lede); }}
.badge {{ display: inline-block; background: var(--accent); color: #fff; border-radius: 999px;
  padding: 0.15rem 0.75rem; font-weight: 600; }}
.card .online {{ color: var(--ok); }}
.card .offline {{ color: var(--err); }}
.meta {{ font-family: ui-monospace, Consolas, monospace; font-size: 0.9rem; }}
</style>
</head>
<body>
<header><h1>Panel gracza SkyCraft</h1></header>
<main>
<section class="card"><p>Zalogowany: <strong>{player}</strong></p></section>
<section class="card"><p>Serwer świata: <strong class="{status}">{status}</strong> <small>({world})</small></p></section>
<section class="card"><p><span class="badge">Wersja: {version}</span> <span class="meta">kontener: {host}</span></p></section>
</main>
</body>
</html>
"""


def world_status(url):
    """'online', gdy serwer świata odpowie w ciągu TIMEOUT_S sekund (jakimkolwiek kodem), inaczej 'offline'."""
    if not url:
        return "offline"
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_S):
            return "online"
    except urllib.error.HTTPError:
        return "online"  # serwer odpowiedział, choćby kodem błędu
    except (urllib.error.URLError, OSError, ValueError):
        return "offline"


@app.get("/")
def index():
    world = os.environ.get("WORLD_SERVER_URL", "")
    return PAGE.format(
        player=escape(request.headers.get("X-MS-CLIENT-PRINCIPAL-NAME", "niezalogowany")),
        status=world_status(world),
        world=escape(world or "brak ustawienia WORLD_SERVER_URL"),
        version=escape(os.environ.get("APP_VERSION", "1")),
        host=escape(socket.gethostname()),
    )
