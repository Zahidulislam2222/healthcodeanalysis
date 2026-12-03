"""Typed environment boundary for native WordPress build/deployment tooling."""

from __future__ import annotations

import ipaddress
from dataclasses import dataclass, field
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

if TYPE_CHECKING:
    from pathlib import Path


# Narrowest acceptable trust scope per IP version (protocol policy, not deployment data).
MIN_PREFIX = {4: 8, 6: 48}
IPV4_MAPPED = ipaddress.IPv6Network("::ffff:0:0/96")


@dataclass(frozen=True)
class NativeEnvironment:
    wp_image: str
    db_image: str
    cli_image: str
    edge_image: str
    wp_port: int
    db_name: str
    db_user: str
    db_password: str = field(repr=False)
    db_root_password: str = field(repr=False)
    admin_user: str
    admin_password: str = field(repr=False)
    admin_email: str
    site_url: str
    wp_environment_type: str
    trusted_proxy_cidrs: tuple[str, ...] = ()
    # Optional (2026-12): enables AI answers in the site guide when set; never rendered into builds.
    healthcode_openrouter_key: str = field(default="", repr=False)

    @classmethod
    def load(cls, path: Path) -> NativeEnvironment:
        values = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.lstrip().startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                values[key.strip().lower()] = value.strip()
        expected = set(cls.__dataclass_fields__)
        # Added 2026-12; older deployment files without it keep working and trust no proxy.
        values.setdefault("trusted_proxy_cidrs", "")
        values.setdefault("healthcode_openrouter_key", "")
        if set(values) != expected:
            raise ValueError("Environment keys differ from the typed settings contract")
        instance = cls(
            wp_image=values["wp_image"],
            db_image=values["db_image"],
            cli_image=values["cli_image"],
            edge_image=values["edge_image"],
            wp_port=int(values["wp_port"]),
            db_name=values["db_name"],
            db_user=values["db_user"],
            db_password=values["db_password"],
            db_root_password=values["db_root_password"],
            admin_user=values["admin_user"],
            admin_password=values["admin_password"],
            admin_email=values["admin_email"],
            site_url=values["site_url"],
            wp_environment_type=values["wp_environment_type"],
            trusted_proxy_cidrs=parse_networks(values["trusted_proxy_cidrs"]),
            healthcode_openrouter_key=values["healthcode_openrouter_key"],
        )
        if not 1 <= instance.wp_port <= 65535:
            raise ValueError("Invalid WordPress port")
        if instance.wp_environment_type not in {"local", "development", "staging", "production"}:
            raise ValueError("Invalid WordPress environment type")
        parsed = urlsplit(instance.site_url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("Invalid site URL")
        if instance.wp_environment_type == "production" and parsed.scheme != "https":
            raise ValueError("Production requires HTTPS")
        key = instance.healthcode_openrouter_key
        if key and (not key.startswith("sk-or-") or any(c.isspace() for c in key)):
            raise ValueError("HEALTHCODE_OPENROUTER_KEY must be an OpenRouter key or empty")
        if not all((instance.db_password, instance.db_root_password, instance.admin_password)):
            raise ValueError("Required private credentials are missing")
        return instance


def parse_networks(value: str) -> tuple[str, ...]:
    """Comma-separated proxy networks the gateway may trust for the client address; empty locally.

    Only narrow private/loopback ranges qualify: a proxy is a specific host or bridge, so broad or
    public ranges (or IPv4-mapped IPv6, whose nginx handling is unverified) are refused.
    """
    networks = []
    for item in (part.strip() for part in value.split(",")):
        if not item:
            continue
        network = ipaddress.ip_network(item, strict=True)
        minimum = MIN_PREFIX[network.version]
        if network.prefixlen < minimum:
            raise ValueError(f"Proxy network {network} is broader than /{minimum}")
        if isinstance(network, ipaddress.IPv6Network) and network.subnet_of(IPV4_MAPPED):
            raise ValueError("IPv4-mapped IPv6 proxy networks are not supported")
        if not (network.is_private or network.is_loopback):
            raise ValueError(f"Proxy network {network} is not private or loopback")
        networks.append(str(network))
    return tuple(networks)
