"""Offline smoke tests against real Home Assistant Core and simulated EZVIZ."""

import json
from pathlib import Path
from unittest.mock import patch

import pytest
from homeassistant import bootstrap, core, loader
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import device_registry as dr
from pyezvizapi.exceptions import EzvizAuthVerificationCode

from custom_components.ez_doorberll_local.const import DOMAIN
from custom_components.ez_doorberll_local.inventory import inventory

ROOT = Path(__file__).resolve().parents[1]
DEVICES = {}
for model in ["hp7", "bc1c"]:
    DEVICES.update(
        json.loads((ROOT / "tests" / "fixtures" / f"{model}.json").read_text())
    )


def test_inventory():
    assert inventory(DEVICES) == {
        "DEMO00001": {"model": "HP7", "name": "Demo entrance"},
        "DEMO00002": {"model": "BC1C", "name": "Demo garden"},
    }
    assert not inventory(
        {
            "a": None,
            "b": {"deviceInfos": {"deviceType": "HP70"}},
            "c": {"deviceInfos": {"deviceSerial": "x", "deviceType": "BC1C"}},
        }
    )


@pytest.mark.asyncio
async def test_setup(tmp_path):
    (tmp_path / "custom_components").symlink_to(ROOT / "custom_components")
    hass = core.HomeAssistant(str(tmp_path))
    loader.async_setup(hass)
    hass.config.skip_pip = True
    monkey = patch.object(bootstrap, "DEFAULT_INTEGRATIONS", {"http", "websocket_api"})
    monkey.start()
    try:
        assert await bootstrap.async_from_config_dict(
            {
                "homeassistant": {
                    "name": "Test",
                    "latitude": 0,
                    "longitude": 0,
                    "elevation": 0,
                    "time_zone": "UTC",
                    "unit_system": "metric",
                }
            },
            hass,
        )
        flow = hass.config_entries.flow

        async def start():
            return await flow.async_init(DOMAIN, context={"source": "user"})

        creds = {
            "region": "eu",
            "email": "demo@example.invalid",
            "password": "synthetic-only",
        }
        with patch(f"custom_components.{DOMAIN}.config_flow.EzvizClient") as factory:
            client = factory.return_value
            client.login.side_effect = [
                OSError(),
                EzvizAuthVerificationCode("test"),
                None,
            ]
            client.get_device_infos.return_value = DEVICES
            form = await start()
            step = await flow.async_configure(form["flow_id"], creds)
            assert step["errors"] == {"base": "cannot_connect"}
            step = await flow.async_configure(step["flow_id"], creds)
            assert step["step_id"] == "verify"
            step = await flow.async_configure(step["flow_id"], {"code": "012345"})
            assert step["step_id"] == "devices"
            done = await flow.async_configure(
                step["flow_id"], {"devices": list(DEVICES)}
            )
            await hass.async_block_till_done()
            entry = done["result"]
            assert entry.state is ConfigEntryState.LOADED
            assert entry.data == {"devices": inventory(DEVICES), "region": "eu"}
            assert "ezviz" in hass.config.components
            assert client.close_session.call_count == 2
            reg = dr.async_get(hass)
            ids = {d.id for d in dr.async_entries_for_config_entry(reg, entry.entry_id)}
            assert len(ids) == 2
            assert await hass.config_entries.async_reload(entry.entry_id)
            assert {
                d.id for d in dr.async_entries_for_config_entry(reg, entry.entry_id)
            } == ids
            second = await start()
            assert (await flow.async_configure(second["flow_id"], creds))[
                "reason"
            ] == "already_configured"
            assert client.get_device_infos.call_count == 1
            await hass.config_entries.async_remove(entry.entry_id)
            await hass.async_block_till_done()
            assert not dr.async_entries_for_config_entry(reg, entry.entry_id)
    finally:
        monkey.stop()
        await hass.async_stop(force=True)
