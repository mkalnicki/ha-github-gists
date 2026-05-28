from __future__ import annotations

import logging

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, SupportsResponse
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.entity_platform import (
    AddEntitiesCallback,
    async_get_current_platform,
)

from .const import DOMAIN, SERVICE_ATTR_DATA, SERVICE_READ_GIST, SERVICE_UPDATE_GIST
from .coordinator import GithubGistsCoordinator
from .entity import GistFileEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: GithubGistsCoordinator = hass.data[DOMAIN][entry.entry_id]

    async_add_entities(
        GistFileEntity(coordinator, key) for key in coordinator.data
    )

    platform = async_get_current_platform()

    if not hass.services.has_service(DOMAIN, SERVICE_READ_GIST):
        platform.async_register_entity_service(
            SERVICE_READ_GIST,
            {},
            "async_read_gist",
            supports_response=SupportsResponse.ONLY,
        )

    if not hass.services.has_service(DOMAIN, SERVICE_UPDATE_GIST):
        platform.async_register_entity_service(
            SERVICE_UPDATE_GIST,
            {vol.Required(SERVICE_ATTR_DATA): cv.string},
            "async_update_gist",
        )
