"""Persistent devices."""

import asyncio
from pathlib import Path

from homeassistant.helpers.storage import Store


class DevicesStore:

    def __init__(self, hass):
        self.hass = hass
        self.store = Store(hass, 1, "aguaiot.devices", atomic_writes=True)
        self.lock = asyncio.Lock()
        self.devices_dict = {}

    async def store_exists(self):
        file_path = Path(self.store.path)
        return file_path.exists() or any(
            file_path.parent.glob(f"{file_path.name}.corrupt.*")
        )

    async def _load(self):
        self.devices_dict = await self.store.async_load()
        if self.devices_dict is None and await self.hass.async_add_executor_job(
            self.store_exists()
        ):
            raise ValueError("Unreadable devices storage")
        print(f"_load : {self.devices_dict}")

    async def _check_device_exists(self, hass, device):
        """Check if one device exists"""
        if not self.devices_dict:
            await self._load()
        return device.id_device in self.devices_dict

    async def store_devices(self, devices):
        """Store devices informations."""
        for device in devices:
            self.devices_dict[device.id_device] = device.export_cache()
        await self.store.async_save(self.devices_dict)

    async def load_devices(self):
        """Load and return a list of devices"""
        if not self.devices_dict:
            await self._load()
        devices = [v for k, v in self.devices_dict.items()]
        print(f"load_devices : {devices}")
        return devices


async def store_devices(hass, devices):
    devices_store = DevicesStore(hass)
    await devices_store.store_devices(devices)


async def devices_storage_exists(hass):
    """Check if a storage exists and load devices"""
    store_devices = DevicesStore(hass)
    return await store_devices.store_exists()


async def load_stored_devices(aguaiot):
    store_devices = DevicesStore(aguaiot.hass)
    devices = await store_devices.load_devices()
    from .aguaiot import Device
    return [Device(
        dev.get('id'),
        dev.get('id_device'),
        dev.get('id_product'),
        dev.get('product_serial'),
        dev.get('name'),
        dev.get('is_online'),
        dev.get('name_product'),
        dev.get('id_registers_map'),
        aguaiot,
        dev.get('device_info'),
        dev.get('register_map'),
        dev.get('mac'),
        ) for dev in devices]
