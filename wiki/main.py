"""Template macros for the wiki."""

import os
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
for candidate in (HERE, HERE.parent):
    if (candidate / "mkdocs_env.py").exists():
        if str(candidate) not in sys.path:
            sys.path.insert(0, str(candidate))
        break

from mkdocs_env import load_site_env  # pylint: disable=wrong-import-position
SERVICE_SUBDOMAINS = {
    "authentik": "authentik",
    "blog": "blog",
    "code-server": "code",
    "coordinator": "church",
    "cutco": "cutco",
    "discord-cleanup": "cleanup",
    "docs": "wiki",
    "dockwatch": "watch",
    "dozzle": "logs",
    "ether": "ether",
    "files": "files",
    "homepage": "home",
    "immich": "photos",
    "notifiarr": "notifiarr",
    "plex": "plex",
    "posterizarr": "posters",
    "privatebin": "bin",
    "prowlarr": "manager",
    "radarr": "movies",
    "sabnzbd": "sabnzb",
    "seerr": "requests",
    "sonarr": "series",
    "starr": "starr",
    "tautulli": "tautulli",
    "titlecards": "cards",
    "traefik": "traefik",
    "unmanic": "transcode",
}

load_site_env()

def define_env(env):
    """Register site variables and template macros."""

    domain = os.getenv("DOMAIN", "anthonychild.com")
    env.variables["domain"] = domain

    author = os.getenv("AUTHOR", "Anthony Child")
    env.variables["author"] = author

    env.variables["current_year"] = str(datetime.now().year)

    @env.macro
    def service_url(service: str) -> str:
        subdomain = SERVICE_SUBDOMAINS.get(service.lower(), service.lower())
        url = f"https://{subdomain}.{domain}"
        return url

    @env.macro
    def email_link(text: str = "Contact Me") -> str:
        email = os.getenv("EMAIL", "anthony@anthonychild.com")
        display = email[::-1]
        return f'<a href="mailto:{email}">{text}</a> <small>(reverse: {display})</small>'
