"""CLI: inventario, configuración y reportes."""
import argparse
import csv
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

from app import clients

log = logging.getLogger("netauto")
UP = {"reachable", "online", "up"}


def collect(sources):
    devices, errors = [], []
    for name, function in sources.items():
        try:
            devices += function()
        except Exception as exc:  # una fuente caída no detiene a las demás
            log.error("%s: %s", name, exc)
            errors.append(name)
    return devices, errors


def summarize(devices, errors):
    down = [d for d in devices if str(d["estado"]).lower() not in UP]
    text = f"**Estado de red**: {len(devices)} equipos, {len(down)} con alerta"
    text += "".join(f"\n- {d['nombre']} ({d['origen']}): {d['estado']}"
                    for d in down[:10])
    if errors:
        text += f"\n\nSin respuesta: {', '.join(errors)}"
    return text


def write_report(devices, folder="reports"):
    Path(folder).mkdir(exist_ok=True)
    path = Path(folder) / f"inventario_{datetime.now():%Y%m%d_%H%M%S}.csv"
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, ["origen", "nombre", "ip", "estado"])
        writer.writeheader()
        writer.writerows(devices)
    return path


def loopback_payload(number, ip, description):
    return {"ietf-interfaces:interface": {
        "name": f"Loopback{number}",
        "description": description,
        "type": "iana-if-type:softwareLoopback",
        "enabled": True,
        "ietf-ip:ipv4": {"address": [{"ip": ip, "netmask": "255.255.255.255"}]},
    }}


def configure(args):
    payload = loopback_payload(args.number, args.ip, "Creada por netauto")
    if not args.apply:
        log.info("Simulación (use --apply): %s", payload)
        return
    path = f"ietf-interfaces:interfaces/interface=Loopback{args.number}"
    clients.restconf("PUT", path, payload)
    log.info("Verificación: %s", clients.restconf("GET", path))
    clients.webex_notify(f"Loopback{args.number} ({args.ip}) configurada")


def main():
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(prog="netauto")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("report")
    config = commands.add_parser("configure")
    config.add_argument("--number", type=int, default=100)
    config.add_argument("--ip", default="10.100.100.1")
    config.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    if args.command == "configure":
        configure(args)
        return 0
    available = {"CSR1000v": ("IOSXE_HOST", clients.iosxe_devices),
                 "DNA Center": ("DNAC_HOST", clients.dnac_devices),
                 "Meraki": ("MERAKI_API_KEY", clients.meraki_devices)}
    devices, errors = collect({name: function for name, (key, function)
                               in available.items() if os.getenv(key)})
    log.info("Reporte: %s", write_report(devices))
    clients.webex_notify(summarize(devices, errors))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
