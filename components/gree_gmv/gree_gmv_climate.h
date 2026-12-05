#pragma once

#include "esphome/components/climate/climate.h"
#include "esphome/components/select/select.h"
#include "esphome/core/component.h"
#include "gree_gmv.h"

namespace esphome::gree_gmv {

enum class SwingSupport : uint8_t { NONE, VERTICAL, BOTH };

class GreeGMVClimate;

/// Vertical vane position (0x71 byte 2), for the settings HA's swing modes can't express:
/// fixed angles and band swings. Option order must match VANE_OPTIONS in climate.py.
class GreeGMVVaneSelect : public select::Select {
 public:
  void set_parent(GreeGMVClimate *parent) { this->parent_ = parent; }

 protected:
  void control(size_t index) override;
  GreeGMVClimate *parent_{nullptr};
};

class GreeGMVClimate : public climate::Climate, public Component, public GreeGMVUnit {
 public:
  void set_parent(GreeGMV *parent) { this->parent_ = parent; }
  void set_address(uint16_t address) { this->address_ = address; }
  uint16_t get_address() const override { return this->address_; }
  void set_swing_support(SwingSupport swing) { this->swing_support_ = swing; }
  void set_vane_select(GreeGMVVaneSelect *vane) { this->vane_ = vane; }
  void write_swing_v(uint8_t value);

  void setup() override;
  void dump_config() override;
  void on_message(const Message &msg) override;

 protected:
  climate::ClimateTraits traits() override;
  void control(const climate::ClimateCall &call) override;
  void publish_from_bus_();

  GreeGMV *parent_{nullptr};
  uint16_t address_{0};
  SwingSupport swing_support_{SwingSupport::VERTICAL};
  GreeGMVVaneSelect *vane_{nullptr};

  bool power_{false};
  uint8_t gree_mode_{MODE_COOL};
  uint8_t gree_fan_{FAN_AUTO};
  uint8_t swing_v_{SWING_OFF};
  uint8_t swing_h_{SWING_OFF};
  float min_temp_{16.0f};
  float max_temp_{30.0f};

  // Last published snapshot, so a repeated identical broadcast does not spam Home Assistant.
  bool published_{false};
  bool last_power_{false};
  uint8_t last_mode_{0}, last_fan_{0}, last_swing_v_{0}, last_swing_h_{0};
  float last_target_{NAN}, last_current_{NAN};
};

}  // namespace esphome::gree_gmv
