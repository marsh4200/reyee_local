"""Switch — Forced Switch (strict primary/backup) toggle."""
import logging

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory

from .const import DOMAIN
from .entity import ReyeeRouterEntity
from .switch_hub import is_switch_entry, async_setup_platform_for_switch, setup_router_switches
from .subentries import NETWORK, bind
from .coordinator import FEATURES

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry, async_add_entities):
    if is_switch_entry(entry):
        return await async_setup_platform_for_switch(hass, entry, async_add_entities, "switch")
    await setup_router_switches(hass, entry, async_add_entities, "switch")
    async_add_entities = bind(entry, async_add_entities, NETWORK)
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        ReyeeForcedSwitch(coordinator, entry),
        ReyeeFlowControlSwitch(coordinator, entry),
    ])

    seen_leds = set()

    def _add_leds():
        new = []
        for d in (coordinator.data or {}).get("led_devices", []):
            sn = d.get("sn")
            if sn and sn not in seen_leds:
                seen_leds.add(sn)
                new.append(ReyeeDeviceLedSwitch(coordinator, entry, sn))
        if new:
            async_add_entities(new)

    _add_leds()
    entry.async_on_unload(coordinator.async_add_listener(_add_leds))

    seen_ssids = set()

    def _add_ssids():
        new = []
        for ss in (coordinator.data or {}).get("ssids", []):
            wid = ss.get("wlan_id")
            if wid and wid not in seen_ssids:
                seen_ssids.add(wid)
                new.append(ReyeeSsidSwitch(coordinator, entry, wid))
        if new:
            async_add_entities(new)

    _add_ssids()
    entry.async_on_unload(coordinator.async_add_listener(_add_ssids))

    seen_feats = set()

    def _add_features():
        new = []
        for key in (coordinator.data or {}).get("features", {}):
            if key not in seen_feats:
                seen_feats.add(key)
                new.append(ReyeeFeatureSwitch(coordinator, entry, key))
        if new:
            async_add_entities(new)

    _add_features()
    entry.async_on_unload(coordinator.async_add_listener(_add_features))


# Display names for the router features (the entity IDs still come from the
# names in coordinator.FEATURES, so they don't change).
_FEATURE_NAMES = {
    "hwnat": "Hardware NAT",
    "firewall_extern": "SIP ALG",
    "igmpproxy": "IGMP proxy",
    "line_detection": "WAN link detection",
    "radioLb": "Wi-Fi load balancing",
}


class _RouterSwitch(ReyeeRouterEntity, SwitchEntity):
    _platform = "switch"


class ReyeeForcedSwitch(_RouterSwitch):
    """When on, all traffic uses the master WAN unless it drops."""

    _attr_icon = "mdi:call-split"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry, "forced_switch",
                         "Forced failover", "reyee_forced_switch")

    @property
    def is_on(self):
        return (self.coordinator.data or {}).get("mllb", {}).get("backup_discon") == "1"

    async def async_turn_on(self, **kwargs):
        await self.coordinator.async_set_forced_switch(True)

    async def async_turn_off(self, **kwargs):
        await self.coordinator.async_set_forced_switch(False)


class ReyeeFlowControlSwitch(_RouterSwitch):
    """Master traffic-control (bandwidth management) on/off."""
    _attr_icon = "mdi:speedometer"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, entry):
        super().__init__(coordinator, entry, "flow_control_switch",
                         "Flow control", "reyee_flow_control")

    @property
    def is_on(self):
        return (self.coordinator.data or {}).get("flowctrl", {}).get("tcSwitch") == "on"

    async def async_turn_on(self, **kwargs):
        await self.coordinator.async_set_flow_control(True)

    async def async_turn_off(self, **kwargs):
        await self.coordinator.async_set_flow_control(False)


class ReyeeSsidSwitch(_RouterSwitch):
    """Enable/disable a single WiFi SSID via the AC controller."""
    _attr_icon = "mdi:wifi"

    def __init__(self, coordinator, entry, wlan_id):
        self._wid = wlan_id
        self.coordinator = coordinator
        s = self._ssid()
        super().__init__(coordinator, entry, f"ssid_{wlan_id}",
                         legacy_id=f"reyee_wifi_{s.get('name') if s else wlan_id}")

    def _ssid(self):
        for s in (self.coordinator.data or {}).get("ssids", []):
            if s.get("wlan_id") == self._wid:
                return s
        return None

    @property
    def name(self):
        s = self._ssid()
        return f"Wi-Fi {s.get('name') if s else self._wid}"

    @property
    def is_on(self):
        s = self._ssid()
        return bool(s and s.get("enabled"))

    @property
    def icon(self):
        return "mdi:wifi" if self.is_on else "mdi:wifi-off"

    @property
    def extra_state_attributes(self):
        s = self._ssid() or {}
        return {"vlan": s.get("vlan"), "guest": s.get("guest"),
                "hidden": s.get("hidden"), "wlan_id": self._wid}

    async def async_turn_on(self, **kwargs):
        await self.coordinator.async_set_ssid_enabled(self._wid, True)

    async def async_turn_off(self, **kwargs):
        await self.coordinator.async_set_ssid_enabled(self._wid, False)


class ReyeeDeviceLedSwitch(_RouterSwitch):
    """LED on/off for one Reyee device, targeted by serial (auto-detected)."""
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, entry, serial):
        self._sn = serial
        self.coordinator = coordinator
        d = self._dev()
        super().__init__(coordinator, entry, f"led_{serial}",
                         legacy_id=f"reyee_led_{d.get('name') or 'device_' + serial[-4:]}")

    def _dev(self):
        for d in (self.coordinator.data or {}).get("led_devices", []):
            if d.get("sn") == self._sn:
                return d
        return {}

    @property
    def name(self):
        d = self._dev()
        label = d.get("name") or f"Device {self._sn[-4:]}"
        return f"LED {label}"

    @property
    def is_on(self):
        return self._sn not in (self.coordinator.data or {}).get("led_off_serials", [])

    @property
    def icon(self):
        return "mdi:led-on" if self.is_on else "mdi:led-off"

    @property
    def extra_state_attributes(self):
        return {"serial": self._sn, "device": self._dev().get("name")}

    async def async_turn_on(self, **kwargs):
        await self.coordinator.async_set_device_led(self._sn, True)

    async def async_turn_off(self, **kwargs):
        await self.coordinator.async_set_device_led(self._sn, False)


class ReyeeFeatureSwitch(_RouterSwitch):
    """On/off for a router feature (Hardware NAT, SIP ALG, IGMP proxy, ...)."""
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator, entry, key):
        self._key = key
        spec = next(f for f in FEATURES if f[0] == key)
        super().__init__(coordinator, entry, f"feature_{key}",
                         _FEATURE_NAMES.get(key, spec[5]), f"reyee_{spec[5]}")
        self._attr_icon = spec[6]

    @property
    def available(self):
        return super().available and self._key in (self.coordinator.data or {}).get("features", {})

    @property
    def is_on(self):
        f = (self.coordinator.data or {}).get("features", {}).get(self._key)
        return bool(f and f.get("on"))

    async def async_turn_on(self, **kwargs):
        await self.coordinator.async_set_feature(self._key, True)

    async def async_turn_off(self, **kwargs):
        await self.coordinator.async_set_feature(self._key, False)
