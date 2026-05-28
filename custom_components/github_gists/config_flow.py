from __future__ import annotations

import logging

from homeassistant.helpers.config_entry_oauth2_flow import AbstractOAuth2FlowHandler

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class GithubGistsFlowHandler(AbstractOAuth2FlowHandler, domain=DOMAIN):
    VERSION = 1

    @property
    def logger(self) -> logging.Logger:
        return _LOGGER

    @property
    def extra_authorize_data(self) -> dict:
        # Restrict OAuth scope to gists only
        return {"scope": "gist"}
