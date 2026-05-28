from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    ATTR_DESCRIPTION,
    ATTR_FILENAME,
    ATTR_GIST_ID,
    ATTR_PUBLIC,
    ATTR_URL,
    DOMAIN,
    GITHUB_API_BASE,
)
from .coordinator import GithubGistsCoordinator

_GITHUB_HEADERS = {"Accept": "application/vnd.github+json"}


class GistFileEntity(CoordinatorEntity[GithubGistsCoordinator], SensorEntity):
    _attr_has_entity_name = True
    _attr_icon = "mdi:cloud-outline"

    def __init__(self, coordinator: GithubGistsCoordinator, gist_key: str) -> None:
        super().__init__(coordinator)
        self._gist_key = gist_key
        data = coordinator.data[gist_key]
        self._gist_id: str = data["gist_id"]
        self._filename: str = data["filename"]
        self._attr_unique_id = f"{gist_key}"
        self._attr_name = _filename_to_name(self._filename)

    @property
    def _data(self) -> dict[str, Any]:
        return self.coordinator.data.get(self._gist_key, {})

    @property
    def available(self) -> bool:
        return super().available and self._gist_key in self.coordinator.data

    @property
    def native_value(self) -> str | None:
        return self._data.get("updated_at")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        d = self._data
        return {
            ATTR_GIST_ID: d.get("gist_id"),
            ATTR_FILENAME: d.get("filename"),
            ATTR_DESCRIPTION: d.get("description"),
            ATTR_URL: d.get("url"),
            ATTR_PUBLIC: d.get("public"),
        }

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            entry_type=DeviceEntryType.SERVICE,
            identifiers={(DOMAIN, self.coordinator.entry.entry_id)},
            name="GitHub Gists",
            manufacturer="GitHub",
        )

    @property
    def gist_id(self) -> str:
        return self._gist_id

    @property
    def filename(self) -> str:
        return self._filename

    # --- Service methods ---

    async def async_read_gist(self) -> dict[str, Any]:
        resp = await self.coordinator.session.async_request(
            "GET",
            f"{GITHUB_API_BASE}/gists/{self._gist_id}",
            headers=_GITHUB_HEADERS,
        )
        resp.raise_for_status()
        data: dict[str, Any] = await resp.json()

        file_info = data.get("files", {}).get(self._filename, {})
        content: str = file_info.get("content", "")

        # GitHub truncates files >1 MB — fetch raw URL if needed
        if file_info.get("truncated"):
            raw_url: str = file_info.get("raw_url", "")
            if raw_url:
                raw_resp = await self.coordinator.session.async_request(
                    "GET", raw_url, headers=_GITHUB_HEADERS
                )
                raw_resp.raise_for_status()
                content = await raw_resp.text()

        return {"content": content}

    async def async_update_gist(self, data: str) -> None:
        resp = await self.coordinator.session.async_request(
            "PATCH",
            f"{GITHUB_API_BASE}/gists/{self._gist_id}",
            json={"files": {self._filename: {"content": data}}},
            headers=_GITHUB_HEADERS,
        )
        resp.raise_for_status()
        await self.coordinator.async_request_refresh()


def _filename_to_name(filename: str) -> str:
    name = filename.rsplit(".", 1)[0]
    return name.replace("_", " ").replace("-", " ").title()
