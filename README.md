# Home Assistant Smart Control

This custom integration reads current power (W) and cumulative energy (kWh) from E.ON Smart Control. This fork targets Home Assistant Core 2026.12.1.

## Installation

### HACS

1. In HACS, open **⋮ → Custom repositories**.
2. Add [`Bloeckchengrafik/homeassistant-smartcontrol-fork`](https://github.com/Bloeckchengrafik/homeassistant-smartcontrol-fork) as an **Integration**.
3. Open **Smart Control** in HACS and select **Download**.

For a manual installation, copy `custom_components/smart_control` into the `custom_components` directory of your Home Assistant configuration.

### Set up in Home Assistant

Restart Home Assistant after downloading the integration. Go to **Settings → Devices & services → Add integration**, search for **Smart Control**, and enter your E.ON account email address and password.

### Existing YAML installations

Existing YAML installations can keep using the configuration below. Configure each account once to avoid duplicate sensors.

```yaml
sensor:
  - platform: smart_control
    username: !secret smart_control_username
    password: !secret smart_control_password
```

Set `smart_control_username` and `smart_control_password` in `secrets.yaml` to your E.ON account email address and password. Existing YAML configurations can keep their current settings.
