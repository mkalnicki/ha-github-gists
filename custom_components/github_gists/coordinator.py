from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.config_entry_oauth2_flow import OAuth2Session
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DEFAULT_SCAN_INTERVAL, DOMAIN, GITHUB_API_BASE

_LOGGER = logging.getLogger(__name__)

_GITHUB_HEADERS = {"Accept": "application/vnd.github+json"}


class GithubGistsCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        session: OAuth2Session,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{entry.entry_id}",
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self.entry = entry
        self.session = session

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            gists = await self._fetch_all_gists()
        except Exception as err:
            raise UpdateFailed(f"Error communicating with GitHub API: {err}") from err

        result: dict[str, Any] = {}
        for gist in gists:
            gist_id = gist["id"]
            for filename, file_info in gist.get("files", {}).items():
                key = f"{gist_id}_{filename}"
                result[key] = {
                    "gist_id": gist_id,
                    "filename": filename,
                    "description": gist.get("description") or "",
                    "url": gist.get("html_url", ""),
                    "public": gist.get("public", False),
                    "updated_at": gist.get("updated_at", ""),
                    "raw_url": file_info.get("raw_url", ""),
                }
        return result

    async def _fetch_all_gists(self) -> list[dict[str, Any]]:
        gists: list[dict[str, Any]] = []
        page = 1
        while True:
            resp = await self.session.async_request(
                "GET",
                f"{GITHUB_API_BASE}/gists",
                params={"per_page": 100, "page": page},
                headers=_GITHUB_HEADERS,
            )
            resp.raise_for_status()
            page_data: list[dict[str, Any]] = await resp.json()
            if not page_data:
                break
            gists.extend(page_data)
            if len(page_data) < 100:
                break
            page += 1
        return gists
