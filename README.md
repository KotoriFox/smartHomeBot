# smartHomeBot

## Deye inverter telemetry

Enable **Modbus TCP** on the WiBLE logger, then run `python3 readData.py` on
the Pi. The collector reads holding registers (function `0x03`) on port 502.
It never writes inverter settings.

[The register map](deye_hybrid.yaml) targets the single-phase
SUN-16K-SG01LP1-EU-AM3-P (three MPPTs). It uses the
[Solarman SG0*LP1 profile](https://github.com/davidrapan/ha-solarman/blob/84982c5be1cda2c9642d87dd37e2bffd4aef6b83/custom_components/solarman/inverter_definitions/deye_hybrid.yaml)
and [Deye protocol V118](https://github.com/user-attachments/files/16597960/Deye.Modbus.protocol.V118.pdf).
The main poll retains its existing register ranges; identity and BMS are
optional blocks. An unavailable optional block is logged and its fields are
omitted. A response containing BMS zeros does not prove a BMS is connected.

- Positive `Total Grid Power` is import; negative is export. Negative
  `Battery Power` is charging. `Gen Power` and `Micro-inverter Power` are
  two names for the same auxiliary-port measurement.
- `Total Grid Production` retains its existing output name for Solarman's
  `Total Energy` counter. Use `Total Energy Sold` for grid export.
- Board version fields are raw legacy words, not the full formatted firmware
  versions that Solarman builds from multiple registers.
- DC temperature register `0x005A` is exposed as `DC Temperature` in °C using
  a 0.1 scale with no offset. AC and battery temperatures retain their
  existing conversion.
- `Aux Port Relay Status` replaces `SmartLoad Enable Status`: it reports the
  actual relay state, not whether SmartLoad is configured. `Gen-connected
  Status` reports the generator-ready flag.
- `Time of Use Day Mask` uses bits 0–6 for Monday–Sunday; `Time of use`
  reports the separate enable bit. Alarm/fault words are shown in hex.
- Power/current scaling follows Solarman's default LP1 profile. Solarman
  lists other scale variants for some firmware; compare `Total Grid Power`,
  `Total Load Power`, and `Battery Current` with the inverter display under
  load before relying on them for automation.
