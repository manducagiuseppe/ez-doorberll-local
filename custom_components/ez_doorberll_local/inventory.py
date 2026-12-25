"""Read only the fields needed for the device registry."""

import re


def inventory(records: dict) -> dict[str, dict[str, str]]:
    """Ignore unknown models, missing identities and conflicting serials."""
    result = {}
    if not isinstance(records, dict):
        return result
    for serial, record in records.items():
        if (
            not isinstance(serial, str)
            or not serial.strip()
            or not isinstance(record, dict)
        ):
            continue
        info = record.get("deviceInfos")
        if not isinstance(info, dict) or info.get("deviceSerial", serial) != serial:
            continue
        model = info.get("deviceType")
        if not isinstance(model, str):
            continue
        match = re.fullmatch(r"(?:CS-)?(HP7|BC1C)(?:[-( ].*)?", model.strip().upper())
        if not match:
            continue
        family = match[1]
        name = info.get("name")
        result[serial] = {
            "model": family,
            "name": name.strip() if isinstance(name, str) and name.strip() else family,
        }
    return result
