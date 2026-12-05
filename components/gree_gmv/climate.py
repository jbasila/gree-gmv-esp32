"""One climate entity per Gree GMV indoor unit."""

import esphome.codegen as cg
from esphome.components import climate, select
import esphome.config_validation as cv
from esphome.const import CONF_ADDRESS

from . import CONF_GREE_GMV_ID, GreeGMV, gree_gmv_ns

DEPENDENCIES = ["gree_gmv"]
AUTO_LOAD = ["select"]

GreeGMVClimate = gree_gmv_ns.class_("GreeGMVClimate", climate.Climate, cg.Component)
SwingSupport = gree_gmv_ns.enum("SwingSupport", is_class=True)
GreeGMVVaneSelect = gree_gmv_ns.class_("GreeGMVVaneSelect", select.Select)

CONF_SWING = "swing"
# Which louvers the indoor unit can move. Units ignore writes for louvers they lack
# (a write of horizontal swing is echoed back as off), so only offer what exists.
SWING_SUPPORT = {
    "none": SwingSupport.NONE,
    "vertical": SwingSupport.VERTICAL,
    "both": SwingSupport.BOTH,
}


CONF_VANE_POSITION = "vane_position"
# Vertical vane positions, in VANE_VALUES order (gree_gmv_climate.cpp): bus values
# 1, 2, 3..7, 8, 10, 12 (Gree IR swing code + 1, names after IRremoteESP8266).
VANE_OPTIONS = [
    "Stop",
    "Full swing",
    "Up",
    "Middle-up",
    "Middle",
    "Middle-down",
    "Down",
    "Swing low",
    "Swing mid",
    "Swing high",
]


def _vane_needs_louver(config):
    if CONF_VANE_POSITION in config and config[CONF_SWING] == "none":
        raise cv.Invalid(f"{CONF_VANE_POSITION} needs a vane motor; remove it or drop 'swing: none'")
    return config


def _node_address(value):
    value = cv.hex_uint16_t(value)
    if value & 0x7F:
        raise cv.Invalid(
            "address must be a node base (multiple of 0x80), e.g. 0xD000, 0xD080, 0xD100 ..."
        )
    return value


CONFIG_SCHEMA = (
    climate.climate_schema(GreeGMVClimate)
    .extend(
        {
            cv.GenerateID(CONF_GREE_GMV_ID): cv.use_id(GreeGMV),
            cv.Required(CONF_ADDRESS): _node_address,
            cv.Optional(CONF_SWING, default="vertical"): cv.enum(SWING_SUPPORT, lower=True),
            cv.Optional(CONF_VANE_POSITION): select.select_schema(
                GreeGMVVaneSelect, icon="mdi:arrow-up-down"
            ),
        }
    )
    .extend(cv.COMPONENT_SCHEMA)
    .add_extra(_vane_needs_louver)
)


async def to_code(config):
    var = await climate.new_climate(config)
    await cg.register_component(var, config)
    hub = await cg.get_variable(config[CONF_GREE_GMV_ID])
    cg.add(var.set_parent(hub))
    cg.add(var.set_address(config[CONF_ADDRESS]))
    cg.add(var.set_swing_support(config[CONF_SWING]))
    cg.add(hub.register_unit(var))
    if vane_config := config.get(CONF_VANE_POSITION):
        vane = await select.new_select(vane_config, options=VANE_OPTIONS)
        cg.add(vane.set_parent(var))
        cg.add(var.set_vane_select(vane))
