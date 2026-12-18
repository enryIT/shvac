"""Expose observed room conditions as read-only Home Assistant sensors."""

from datetime import datetime, timedelta

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import (
    ATTR_UNIT_OF_MEASUREMENT,
    EVENT_HOMEASSISTANT_STOP,
    PERCENTAGE,
    UnitOfTemperature,
)
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_time_interval,
)
from homeassistant.helpers.typing import ConfigType, DiscoveryInfoType
from homeassistant.util import dt as dt_util

from . import DOMAIN, ROOMS
from .observation import SOURCE_OPTIONS, Observation, Sample, observe

METRICS = {"temperature": "Temperatura", "target": "Obiettivo", "source": "Fonte"}


class RoomSensor(SensorEntity):
    """One history series from the room's observation."""

    _attr_should_poll = False

    def __init__(self, room: str, metric: str) -> None:
        self.metric = metric
        self.room = ROOMS[room]
        self._attr_name = f"{self.room.label} {METRICS[metric]}"
        self._attr_unique_id = f"{DOMAIN}_{room}_{metric}"
        self.entity_id = f"sensor.{self._attr_unique_id}"
        if metric == "source":
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = list(SOURCE_OPTIONS)
        else:
            self._attr_device_class = SensorDeviceClass.TEMPERATURE
            self._attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS

    @callback
    def update_observation(self, observation: Observation) -> None:
        if self.metric == "source":
            self._attr_native_value = observation.source
            attributes: dict[str, object] = {
                "gruppo": self.room.group,
                "ha_split": self.room.has_split,
            }
            for name, reading in observation.signals.items():
                attributes[name] = reading.value
                attributes[f"{name}_freschezza"] = reading.quality
            attributes["domanda"] = observation.demand.value
            attributes["domanda_tipo"] = observation.demand_kind
            attributes["domanda_freschezza"] = observation.demand.quality
        else:
            reading = observation.signals[self.metric]
            self._attr_native_value = reading.value
            attributes = {"freschezza": reading.quality}

        self._attr_extra_state_attributes = attributes
        if self.hass is not None:
            self.async_write_ha_state()


async def async_setup_platform(
    hass: HomeAssistant,
    config: ConfigType,
    async_add_entities: AddEntitiesCallback,
    discovery_info: DiscoveryInfoType | None = None,
) -> None:
    """Watch mapped inputs and expire held readings even without state changes."""
    if discovery_info is None:
        return

    sensors = {room: [RoomSensor(room, metric) for metric in METRICS] for room in ROOMS}
    observations: dict[str, Observation] = {}

    @callback
    def refresh(now: datetime) -> None:
        for room, topology in ROOMS.items():
            samples = {}
            for name, selector in discovery_info[room].items():
                state = hass.states.get(selector["entity"])
                if state is None or state.state in ("unknown", "unavailable"):
                    continue
                attribute = selector.get("attribute")
                value = state.attributes.get(attribute) if attribute else state.state
                if (
                    name == "tpi"
                    and attribute is None
                    and state.attributes.get(ATTR_UNIT_OF_MEASUREMENT) == PERCENTAGE
                ):
                    value = f"{state.state}{PERCENTAGE}"
                samples[name] = Sample(value, state.last_reported, selector["max_age"])
            observation = observe(samples, now, has_split=topology.has_split)
            if observation != observations.get(room):
                observations[room] = observation
                for sensor in sensors[room]:
                    sensor.update_observation(observation)

    @callback
    def state_changed(_event: Event[EventStateChangedData]) -> None:
        refresh(dt_util.utcnow())

    refresh(dt_util.utcnow())
    async_add_entities(
        [sensor for room_sensors in sensors.values() for sensor in room_sensors]
    )
    entity_ids = {
        selector["entity"]
        for selectors in discovery_info.values()
        for selector in selectors.values()
    }
    unsubscribe_state = async_track_state_change_event(hass, entity_ids, state_changed)
    unsubscribe_timer = async_track_time_interval(hass, refresh, timedelta(seconds=5))

    @callback
    def stop(_event: Event) -> None:
        unsubscribe_state()
        unsubscribe_timer()

    hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, stop)
