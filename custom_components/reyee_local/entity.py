"""Shared base for the router (gateway) entities.

Every router entity hangs off the same gateway device, so it uses
`has_entity_name`: Home Assistant shows the short name ("Public IP") on the
device page and prefixes the device name everywhere else.

Entity IDs stay what they always were (``sensor.reyee_public_ip`` and so on):
existing entities keep theirs from the registry, and new installs get the
same IDs because we suggest them here.
"""
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import slugify

from .const import DOMAIN


def gateway_device(entry):
    """Device info for the gateway. Model, firmware and MAC are filled in by
    __init__ once the first poll has read them."""
    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        manufacturer="Ruijie",
        name=entry.title,
        configuration_url=f"http://{entry.data['host']}",
    )


class ReyeeRouterEntity(CoordinatorEntity):
    """Base class for an entity on the gateway device.

    uid:        suffix of the unique ID (unchanged from earlier versions)
    name:       short display name, e.g. "Public IP"
    legacy_id:  the old object ID, e.g. "reyee_public_ip", suggested for new
                installs so entity IDs match earlier versions
    """

    _attr_has_entity_name = True
    _platform = None  # "sensor", "switch", ... set by each subclass

    def __init__(self, coordinator, entry, uid, name=None, legacy_id=None):
        super().__init__(coordinator)
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_{uid}"
        self._attr_device_info = gateway_device(entry)
        if name is not None:
            self._attr_name = name
        if self._platform and legacy_id:
            self.entity_id = f"{self._platform}.{slugify(legacy_id)}"
