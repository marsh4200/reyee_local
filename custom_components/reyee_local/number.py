"""Number entities — global WiFi per-station rate limit (upload / download)."""
import logging

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import EntityCategory
from homeassistant.const import UnitOfDataRate

from .const import DOMAIN
from .entity import ReyeeRouterEntity
from .subentries import NETWORK, bind

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities = bind(entry, async_add_entities, NETWORK)
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        ReyeeRateLimit(coordinator, entry, "dl"),
        ReyeeRateLimit(coordinator, entry, "ul"),
    ])


class ReyeeRateLimit(ReyeeRouterEntity, NumberEntity):
    """WiFi per-station rate cap in kbps (0 = unlimited)."""
    _attr_native_min_value = 0
    _attr_native_max_value = 1000000
    _attr_native_step = 100
    _attr_native_unit_of_measurement = UnitOfDataRate.KILOBITS_PER_SECOND
    _attr_mode = NumberMode.BOX
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:speedometer-slow"
    _platform = "number"

    def __init__(self, coordinator, entry, direction):
        self._dir = direction
        label = "Download" if direction == "dl" else "Upload"
        super().__init__(coordinator, entry, f"ratelimit_{direction}",
                         f"Wi-Fi {label.lower()} limit per client",
                         f"reyee_rate_limit_{label}")

    @property
    def native_value(self):
        rl = (self.coordinator.data or {}).get("rate_limit", {})
        try:
            return float(rl.get(self._dir, 0))
        except (ValueError, TypeError):
            return 0

    async def async_set_native_value(self, value):
        rl = (self.coordinator.data or {}).get("rate_limit", {"ul": "0", "dl": "0"})
        up = int(float(value)) if self._dir == "ul" else int(float(rl.get("ul", 0)))
        dl = int(float(value)) if self._dir == "dl" else int(float(rl.get("dl", 0)))
        await self.coordinator.async_set_rate_limit(up, dl)
