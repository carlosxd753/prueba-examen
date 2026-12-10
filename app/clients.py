"""Clientes de las APIs. Las credenciales se leen solo de variables de entorno."""
import os
import requests

TIMEOUT = 30


def env(name):
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Falta la variable de entorno {name}")
    return value


def verify_tls():
    return os.getenv("VERIFY_TLS", "true").lower() != "false"


def call(method, url, **kwargs):
    response = requests.request(method, url, timeout=TIMEOUT, **kwargs)
    response.raise_for_status()
    return response.json() if response.content else {}


def dnac_devices():
    base = f"https://{env('DNAC_HOST')}"
    token = call("POST", f"{base}/dna/system/api/v1/auth/token",
                 auth=(env("DNAC_USER"), env("DNAC_PASSWORD")),
                 verify=verify_tls())["Token"]
    data = call("GET", f"{base}/dna/intent/api/v1/network-device",
                headers={"X-Auth-Token": token}, verify=verify_tls())
    return [{"origen": "DNA Center", "nombre": d.get("hostname"),
             "ip": d.get("managementIpAddress"),
             "estado": d.get("reachabilityStatus")} for d in data["response"]]


def meraki_devices():
    base = "https://api.meraki.com/api/v1"
    headers = {"Authorization": f"Bearer {env('MERAKI_API_KEY')}"}
    org = env("MERAKI_ORG_ID")
    data = call("GET", f"{base}/organizations/{org}/devices/availabilities",
                headers=headers)
    return [{"origen": "Meraki", "nombre": d.get("name") or d.get("serial"),
             "ip": "-", "estado": d.get("status")} for d in data]


def restconf(method, path, payload=None):
    url = f"https://{env('IOSXE_HOST')}/restconf/data/{path}"
    media = "application/yang-data+json"
    return call(method, url, json=payload, verify=verify_tls(),
                auth=(env("IOSXE_USER"), env("IOSXE_PASSWORD")),
                headers={"Accept": media, "Content-Type": media})


def webex_notify(text):
    call("POST", "https://webexapis.com/v1/messages",
         headers={"Authorization": f"Bearer {env('WEBEX_TOKEN')}"},
         json={"roomId": env("WEBEX_ROOM_ID"), "markdown": text})


def iosxe_devices():
    data = restconf("GET", "Cisco-IOS-XE-interfaces-oper:interfaces")
    items = data["Cisco-IOS-XE-interfaces-oper:interfaces"]["interface"]
    return [{"origen": "CSR1000v", "nombre": i["name"],
             "ip": i.get("ipv4") or "-",
             "estado": "up" if i["oper-status"] == "if-oper-state-ready"
             else i["oper-status"]}
            for i in items if i["name"] != "Control Plane"]
