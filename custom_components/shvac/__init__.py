"""YAML configuration for the SHVAC observer."""

import probatio as vol
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import discovery
from homeassistant.helpers.typing import ConfigType

from .observation import SIGNALS

DOMAIN = "shvac"

ROOMS = {
    "bagno": ("Bagno", "Idronico"),
    "cucina": ("Cucina", "Dual"),
    "salotto": ("Salotto", "Dual"),
    "studio": ("Studio", "Trial"),
    "camera": ("Camera", "Trial"),
    "disagio": ("Disagio", "Trial"),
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
                    if room != "bagno" or not name.startswith("split_")
                }
            )
            for room in ROOMS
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
