"""Register the selected inventory without opening persistent sessions."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr

from .const import DOMAIN


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Restore the inventory locally, including after offline restarts."""
    registry = dr.async_get(hass)
    for serial, item in entry.data["devices"].items():
        registry.async_get_or_create(
            config_entry_id=entry.entry_id,
            identifiers={(DOMAIN, serial)},
            manufacturer="EZVIZ",
            model=item["model"],
            name=item["name"],
        )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """No listeners or sockets remain after the initial import."""
    return True
