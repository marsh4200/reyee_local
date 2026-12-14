"""Buttons — force a refresh, run the deep probe."""
import logging

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory

from .const import DOMAIN
from .entity import ReyeeRouterEntity
from .ap_hub import setup_router_aps
from .switch_hub import is_switch_entry, async_setup_platform_for_switch, setup_router_switches
from .subentries import NETWORK, bind
from .diagnostics_probe import run_deep_probe

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry, async_add_entities):
    if is_switch_entry(entry):
        return await async_setup_platform_for_switch(hass, entry, async_add_entities, "button")
    await setup_router_switches(hass, entry, async_add_entities, "button")
    await setup_router_aps(hass, entry, async_add_entities, "button")
    async_add_entities = bind(entry, async_add_entities, NETWORK)
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        ReyeeRefreshButton(coordinator, entry),
        ReyeeProbeButton(coordinator, entry),
    ])


class ReyeeRefreshButton(ReyeeRouterEntity, ButtonEntity):
    _platform = "button"
    _attr_icon = "mdi:refresh"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry, "refresh",
                         "Refresh", "reyee_refresh")

    async def async_press(self):
        await self.coordinator.async_request_refresh()


class ReyeeProbeButton(ReyeeRouterEntity, ButtonEntity):
    _platform = "button"
    _attr_icon = "mdi:magnify-scan"
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_entity_registry_enabled_default = False

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry, "deep_probe",
                         "Deep probe", "reyee_deep_probe")

    async def async_press(self):
        await run_deep_probe(self.hass, self.coordinator)

