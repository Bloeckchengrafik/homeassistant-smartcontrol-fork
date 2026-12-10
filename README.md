# Home Assistant Smart Control

This custom integration reads current power (W) and cumulative energy (kWh) from E.ON Smart Control. This fork targets Home Assistant Core 2026.12.1.

## Installation

### HACS

1. In HACS, open **⋮ → Custom repositories**.
2. Add [`Bloeckchengrafik/homeassistant-smartcontrol-fork`](https://github.com/Bloeckchengrafik/homeassistant-smartcontrol-fork) as an **Integration**.
3. Open **Smart Control** in HACS and select **Download**.

For a manual installation, copy `custom_components/smart_control` into the `custom_components` directory of your Home Assistant configuration.

### Configuration

Add the following entry to your existing `sensor:` section in `configuration.yaml`, then restart Home Assistant. If you already have this entry, restart after downloading the integration.

```yaml
sensor:
  - platform: smart_control
    username: !secret smart_control_username
    password: !secret smart_control_password
```

Set `smart_control_username` and `smart_control_password` in `secrets.yaml` to your E.ON account email address and password. Existing YAML configurations can keep their current settings.
