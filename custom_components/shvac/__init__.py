"""YAML configuration for the SHVAC observer."""

from dataclasses import dataclass

import probatio as vol
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import discovery
from homeassistant.helpers.typing import ConfigType

from .observation import SIGNALS

DOMAIN = "shvac"


@dataclass(frozen=True)
class Room:
    label: str
    group: str

    @property
    def has_split(self) -> bool:
        return self.group != "Idronico"


ROOMS = {
    "bagno": Room("Bagno", "Idronico"),
    "cucina": Room("Cucina", "Dual"),
    "salotto": Room("Salotto", "Dual"),
    "studio": Room("Studio", "Trial"),
    "camera": Room("Camera", "Trial"),
    "disagio": Room("Disagio", "Trial"),
}

SIGNAL_SCHEMA = vol.Schema(
    {
        vol.Required("entity"): cv.entity_id,
        vol.Optional("attribute"): cv.string,
        vol.Optional("max_age", default=900): vol.All(
            vol.Coerce(int), vol.Range(min=1)
        ),
    }
)

CONFIG_SCHEMA = vol.Schema(
    {
        vol.Required(DOMAIN): {
            vol.Required(room): vol.Schema(
                {
                    (
                        vol.Required(name)
                        if name in {"temperature", "target"}
                        else vol.Optional(name)
                    ): SIGNAL_SCHEMA
                    for name in SIGNALS
                    if topology.has_split or not name.startswith("split_")
                }
            )
            for room, topology in ROOMS.items()
        }
    },
    extra=vol.ALLOW_EXTRA,
)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Load the sensor platform with the validated room mapping."""
    hass.async_create_task(
        discovery.async_load_platform(
            hass, Platform.SENSOR, DOMAIN, config[DOMAIN], config
        )
    )
    return True
