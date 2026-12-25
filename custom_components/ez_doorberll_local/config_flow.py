"""One-time, read-only EZVIZ inventory import."""

from hashlib import sha256

import probatio as vol
from homeassistant.config_entries import ConfigFlow
from homeassistant.core import callback
from homeassistant.helpers import selector
from pyezvizapi.client import EzvizClient
from pyezvizapi.exceptions import EzvizAuthVerificationCode, PyEzvizError
from requests.exceptions import RequestException

from .const import DOMAIN, REGIONS
from .inventory import inventory


class EzFlow(ConfigFlow, domain=DOMAIN):
    """Keep passwords and login challenges in memory only."""

    VERSION = 1
    _client = None
    _timer = None

    @callback
    def _clear(self):
        if self._timer:
            self._timer.cancel()
            self._timer = None
        if client := self._client:
            self._client = None
            self.hass.async_add_executor_job(client.close_session)

    @callback
    def async_remove(self):
        self._clear()
        super().async_remove()

    async def async_step_user(self, user_input=None):
        if user_input is None:
            return self._login_form()
        region = user_input["region"]
        email = user_input["email"].strip().casefold()
        if region not in REGIONS or not email or not user_input["password"]:
            return self._login_form("invalid_auth")
        identity = sha256(f"{region}:{email}".encode()).hexdigest()
        await self.async_set_unique_id(identity)
        self._abort_if_unique_id_configured()
        self._region = region
        self._client = await self.hass.async_add_executor_job(
            EzvizClient, email, user_input["password"], REGIONS[region], 15
        )
        return await self._import_devices()

    def _login_form(self, error=None):
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required("region", default="eu"): vol.In(list(REGIONS)),
                    vol.Required("email"): str,
                    vol.Required(vol.Secret("password")): str,
                }
            ),
            errors={"base": error} if error else {},
        )

    async def async_step_verify(self, user_input=None):
        if self._client is None:
            return self.async_abort(reason="expired")
        if user_input is None:
            return self.async_show_form(
                step_id="verify",
                data_schema=vol.Schema(
                    {
                        vol.Required(vol.Secret("code")): str,
                    }
                ),
            )
        code = user_input["code"].strip()
        if not code.isascii() or not code.isdigit() or len(code) > 12:
            return await self.async_step_verify()
        self._timer.cancel()
        self._timer = None
        return await self._import_devices(code)

    async def _import_devices(self, code=None):
        client = self._client

        def fetch():
            client.login(sms_code=code)
            return inventory(client.get_device_infos())

        try:
            self._devices = await self.hass.async_add_executor_job(fetch)
        except EzvizAuthVerificationCode:
            if code is None:
                self._timer = self.hass.loop.call_later(180, self._clear)
                return await self.async_step_verify()
            return self._login_form("invalid_auth")
        except RequestException, OSError:
            return self._login_form("cannot_connect")
        except PyEzvizError:
            return self._login_form("login_failed")
        except KeyError, ValueError, TypeError, AttributeError:
            # Raw SDK errors may include private account data.
            return self._login_form("unexpected")
        finally:
            if not self._timer:
                self._clear()
        if not self._devices:
            return self.async_abort(reason="no_devices")
        return await self.async_step_devices()

    async def async_step_devices(self, user_input=None):
        if user_input is not None:
            selected = user_input["devices"]
            if selected and all(key in self._devices for key in selected):
                return self.async_create_entry(
                    title=f"EZVIZ · {self._region.upper()} ({len(selected)})",
                    data={
                        "region": self._region,
                        "devices": {key: self._devices[key] for key in selected},
                    },
                )
        options = [
            {"label": f"{item['name']} · {item['model']} (…{key[-4:]})", "value": key}
            for key, item in self._devices.items()
        ]
        return self.async_show_form(
            step_id="devices",
            data_schema=vol.Schema(
                {
                    vol.Required("devices"): selector.SelectSelector(
                        selector.SelectSelectorConfig(options=options, multiple=True)
                    )
                }
            ),
            errors={"base": "select_device"} if user_input is not None else {},
        )
