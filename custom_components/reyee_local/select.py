"""Select entity — choose the primary WAN uplink."""
import logging

from homeassistant.components.select import SelectEntity

from .const import DOMAIN
from .entity import ReyeeRouterEntity
from .switch_hub import is_switch_entry, async_setup_platform_for_switch, setup_router_switches
from .subentries import NETWORK, bind

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry, async_add_entities):
    if is_switch_entry(entry):
        return await async_setup_platform_for_switch(hass, entry, async_add_entities, "select")
    await setup_router_switches(hass, entry, async_add_entities, "select")
    async_add_entities = bind(entry, async_add_entities, NETWORK)
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ReyeePrimaryWanSelect(coordinator, entry)])


class ReyeePrimaryWanSelect(ReyeeRouterEntity, SelectEntity):
    """Switch which WAN line is primary, from HA."""

    _platform = "select"
    _attr_icon = "mdi:swap-horizontal-bold"

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry, "primary_wan",
                         "Primary WAN", "reyee_primary_wan")

    @property
    def options(self):
        return [l.get("ifname") for l in
                (self.coordinator.data or {}).get("wan_lines", [])
                if l.get("ifname")]

    @property
    def current_option(self):
        for l in (self.coordinator.data or {}).get("wan_lines", []):
            if str(l.get("m")) == "1":
                return l.get("ifname")
        return None

    @property
    def extra_state_attributes(self):
        d = self.coordinator.data or {}
        return {
            "active_uplink": d.get("active_wan"),
            "mode":          (d.get("mllb") or {}).get("mode"),
            "policy":        (d.get("mllb") or {}).get("policy"),
        }

    async def async_select_option(self, option: str):
        _LOGGER.info("Reyee: switching primary WAN to %s", option)
        await self.coordinator.async_set_primary_wan(option)
