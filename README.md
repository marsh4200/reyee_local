<p align="center">
  <img src="images/reyee_ha_logo_bounce.png" width="560" alt="Ruijie Reyee (Local) for Home Assistant" />
</p>

<h1 align="center">Ruijie Reyee (Local)</h1>

<p align="center">
  Local control of Ruijie Reyee gateways, managed switches, PoE switches and access points in Home Assistant.<br/>
  No cloud account, no subscription. Everything runs over your LAN.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-2.1.0-2ea44f?style=flat-square" alt="Version 2.1.0" />
  <img src="https://img.shields.io/badge/Home%20Assistant-2024.1%2B-41BDF5?style=flat-square&logo=homeassistant&logoColor=white" alt="Home Assistant 2024.1+" />
  <a href="https://github.com/hacs/integration"><img src="https://img.shields.io/badge/HACS-Custom-orange?style=flat-square" alt="HACS Custom" /></a>
  <img src="https://img.shields.io/badge/license-MIT-blue?style=flat-square" alt="MIT License" />
</p>

---

**Contents:** [Overview](#overview) · [What's new](#whats-new-in-210) · [Installation](#installation) · [Setup](#setup) · [Router](#router) · [Switches](#switches) · [Access points](#access-points) · [Services](#services) · [Supported hardware](#supported-hardware) · [How it works](#how-it-works) · [Notes](#notes)

## Overview

This integration talks directly to the gateway's built-in eWeb API, the same
interface the Reyee web UI uses. Unlike the official cloud integration, it needs no
Ruijie account and keeps working without internet access.

- **Monitor:** clients, VLANs, WAN throughput, public IP, ports, SSIDs, VPNs
- **Control:** WAN failover, SSIDs, rate limits, port forwards, LEDs, client blocking
- **Switches:** per-port status, enable/disable, VLANs, PoE on/off and power-cycle
- **Access points:** clients per band, channels, utilisation and signal
- **Discovery:** VLANs, WANs, ports, APs, switches and clients are found automatically

## What's new in 2.1.0

- **Neater router page:** entities are sorted into Controls, Sensors,
  Configuration and Diagnostic, the same way the switch and AP pages already were.
- **Shorter names:** the "Reyee" prefix is gone, so the device page shows "Public IP"
  instead of "Reyee Public IP", and "WAN download" instead of "Reyee WAN wan Down".
- **Clearer states:** ports show *Up* / *Down*, WAN roles *Primary* / *Backup*, and
  missing values show as Unknown.
- **Less clutter:** System info and Flow control status (both duplicates) are off by
  default on new installs. Long attribute lists are no longer saved to history.
- **Deep probe report:** now includes the raw wireless and PPPoE data that used to sit
  in the Wi-Fi SSIDs sensor's attributes.

**Upgrading is safe:** entity IDs and unique IDs are unchanged, so automations,
dashboards and history carry over. Outside the device page, Home Assistant now shows
entity names with the device name in front (e.g. "192.168.110.1 Reyee EG105G-V3 Public IP");
rename the device if you'd like that shorter.

## Installation

### HACS (recommended)

1. In HACS, open **⋮ → Custom repositories**.
2. Add `https://github.com/marsh4200/reyee_local` with category **Integration**.
3. Install **Ruijie Reyee (Local)** and restart Home Assistant.

### Manual

Copy `custom_components/reyee_local/` into your `config/custom_components/` folder and restart Home Assistant.

## Setup

1. Go to **Settings → Devices & Services → Add Integration** and choose **Ruijie Reyee (Local)**.
2. Enter the gateway IP, username (default `admin`) and password.
3. Optionally add switches and APs from the router entry with **+ Add switch** and **+ Add AP**.

The polling interval can be set from **10 to 300 seconds** (default 30) under **Configure**.

The integration page is split into four groups:

| Group | Contains |
|---|---|
| **Router** | The gateway and all of its controls |
| **Switches** | Each switch, with its own ports, PoE and VLAN page |
| **Access Points** | The APs the router sees |
| **Connected Devices** | Every tracked client |

## Router

The router's device page is split into Home Assistant's standard cards, so the
things you check every day are on top and the technical detail is out of the way.

| Card | Entities |
|---|---|
| **Controls** | Primary WAN, Wi-Fi *(one switch per SSID)* |
| **Sensors** | Internet, Public IP, Active WAN, *WAN* download / upload, Connected devices, *VLAN* devices, Wi-Fi networks on |
| **Configuration** | Flow control, Forced failover, Hardware NAT, SIP ALG, IGMP proxy, WAN link detection, Wi-Fi load balancing, Wi-Fi download / upload limit per client, LEDs |
| **Diagnostic** | Ports, *WAN* role, *WAN* PPPoE, Port forwards, Switches and APs, OpenVPN / L2TP / PPTP server, Refresh |

Off by default (enable them under the Diagnostic card if you want them):
**Deep probe**, **System info** and **Flow control status**. Model, firmware,
hardware version and MAC are shown on the device card itself.

Lists such as connected clients, port-forward rules and SSIDs are available as
attributes on the matching sensor. They aren't written to the history database.

## Switches

Add a switch with **+ Add switch** on the router entry, then pick it from the list
the router has discovered (or type its IP). ES PoE switches need no password. For NBS
switches, leave the password empty to use the router's.

Switches are read directly when they respond, otherwise through the router.
To remove one, open the **Switches** group's **⋮ → Reconfigure** and tick it.

> **Upgrading from v1.24 or older?** Switches previously added as their own hub are
> moved into the router's Switches group on the first restart, keeping their entity IDs.

| Feature | NBS managed | ES PoE |
|---|:---:|:---:|
| Port link status, speed, traffic, errors, connected devices | ✓ | ✓ |
| Port enable / disable | ✓ | — |
| Port VLAN (access / trunk) | ✓ | ✓ |
| Port description and isolation | ✓ | — |
| RX / TX rate | ✓ | ✓ |
| PoE on / off and power-cycle | — | ✓ |
| PoE power, voltage, current, fault per port | — | ✓ |
| PoE budget: used / total / remaining | — | ✓ |
| VLAN list | create / delete | auto-create |
| Loop detection | ✓ | ✓ |
| Spanning tree, LLDP, DHCP snooping, IGMP snooping, voice VLAN | ✓ | — |
| Uplink port detection | ✓ | ✓ |
| Reboot | ✓ | ✓ |

**Safety:** the uplink port can't be disabled or moved to another VLAN, because doing
so would cut the switch off from the router. Every change uses the same request the
Reyee web UI sends. If the device rejects a change, you get an error and nothing is changed.

## Access points

Add APs with **+ Add AP** on the router entry. No password is needed. Each AP gets:

- Client count (total, 2.4 GHz, 5 GHz) with the client list as an attribute
- Channel and channel busy % per radio
- Weakest client signal (dBm, and which client)
- Data sent / received
- Diagnostics: uplink speed, TX power, noise floor, firmware

To remove an AP, open the **Access Points** group's **⋮ → Reconfigure**.

## Services

| Service | Purpose |
|---|---|
| `set_primary_wan` | Set the primary WAN |
| `set_forced_switch` | Enable or disable forced failover |
| `set_ssid` | Enable or disable an SSID |
| `set_rate_limit` | Set a wireless speed limit |
| `block_device` / `unblock_device` | Block or restore a client's internet access |
| `add_port_forward` / `remove_port_forward` | Manage port forwards |
| `deep_probe` | Run advanced API diagnostics |
| `set_port_description` | Switch: set a port description |
| `set_port_vlan` | Switch: set port VLAN (access / trunk / hybrid) |
| `set_port_isolation` | Switch: port isolation on/off |
| `set_port_rate_limit` | Switch: port bandwidth limit (kbps) |
| `create_vlan` / `delete_vlan` | Switch: create or delete a VLAN |

## Supported hardware

| Model | Type | Status |
|---|---|---|
| EG105G-V3 | Gateway | Tested |
| RG-EW3000GX | Gateway | Tested |
| NBS3100-24GT4SFP-V2 | Managed switch | Tested |
| RG-ES220GS-P | PoE switch (16+4) | Tested |
| RG-ES205GC-P | PoE switch (4+1) | Tested |
| RG-ES210GS-P | PoE switch (8+2 SFP) | Supported |
| RG-ES208GC | Switch (8, no PoE) | Supported |
| RG-ES206GS-P | PoE switch (4+2) | Supported |
| RAP2200(E) | Access point | Tested |
| Other ReyeeOS 2.x devices | | Expected to work |

No model-specific configuration is needed.

## How it works

All traffic goes to the gateway's eWeb API at `/cgi-bin/luci/api/`:

- **Router and NBS switches:** `/api/cmd`. Managed switches are reached through the router using `remoteIp`.
- **ES PoE switches:** `/api/switch` → `doSwitchApi`, relayed by the router.

Login uses the same encrypted process as the official web UI. Changes are verified
after the gateway applies them. There is no telemetry and no external service.

## Notes

- The EG105G-V3 has no built-in Wi-Fi. Wireless data comes from its AP controller.
- Some APs may show their serial number if topology information is incomplete.
- Device status follows the gateway's topology refresh interval.
- The gateway device name is prefixed with its IP so it sorts to the top of the device list.
- Switches need the router entry loaded, because they're reached through it.
- Switch RX/TX rates are reported in kbit/s.

## License

Released under the [MIT License](LICENSE). This project is not affiliated with or
endorsed by Ruijie Networks. "Ruijie" and "Reyee" are trademarks of Ruijie Networks Co., Ltd.
