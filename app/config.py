from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class AdminUser:
    username: str
    password_hash: str


@dataclass(frozen=True)
class Settings:
    database_path: str
    secret_key: str
    session_ttl_seconds: int
    cookie_secure: bool
    admins: list[AdminUser]


def _read_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise RuntimeError(f"Config file not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise RuntimeError("Config file must contain a YAML object")
    return data


def load_settings() -> Settings:
    config_path = Path(os.getenv("APP_CONFIG", "config.yaml")).resolve()
    data = _read_yaml(config_path)

    app_cfg = data.get("app") or {}
    sec_cfg = data.get("security") or {}
    admins_cfg = data.get("admins") or []

    if not isinstance(admins_cfg, list) or not admins_cfg:
        raise RuntimeError("Add at least one admin to config.yaml")

    admins: list[AdminUser] = []
    for item in admins_cfg:
        if not isinstance(item, dict):
            raise RuntimeError("Each admin entry must be a YAML object")
        username = str(item.get("username", "")).strip()
        password_hash = str(item.get("password_hash", "")).strip()
        if not username or not password_hash:
            raise RuntimeError("Each admin needs username and password_hash")
        admins.append(AdminUser(username=username, password_hash=password_hash))

    secret_key = str(sec_cfg.get("secret_key", "")).strip()
    if not secret_key or secret_key == "CHANGE_ME_TO_A_LONG_RANDOM_SECRET":
        # Allowed for local demo, but make it very visible in the server logs.
        print("WARNING: Replace security.secret_key in config.yaml before real deployment.")

    return Settings(
        database_path=str(app_cfg.get("database_path", "./data/registrations.db")),
        secret_key=secret_key or "dev-only-secret",
        session_ttl_seconds=int(sec_cfg.get("session_ttl_seconds", 28800)),
        cookie_secure=bool(sec_cfg.get("cookie_secure", False)),
        admins=admins,
    )
