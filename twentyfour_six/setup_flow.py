"""Setup flow for the 24six provider: account credentials, then a profile and its PIN."""

from __future__ import annotations

import uuid
from dataclasses import replace
from typing import TYPE_CHECKING, Any

import aiohttp
from music_assistant_models.config_entries import ConfigEntry, ConfigValueOption
from music_assistant_models.enums import ConfigEntryType

from music_assistant.models.setup_flow import SetupFlowError

from .constants import (
    API_BASE_URL,
    CONF_DEVICE_ID,
    CONF_DEVICE_SERIAL,
    CONF_EMAIL,
    CONF_PASSWORD,
    CONF_PROFILE_ID,
    CONF_PROFILE_PIN,
)
from .helpers import build_api_headers

if TYPE_CHECKING:
    from music_assistant_models.config_entries import ConfigValueType

    from music_assistant.mass import MusicAssistant
    from music_assistant.models.setup_flow import SetupSession

_CREDENTIAL_ENTRIES = (
    ConfigEntry(key=CONF_EMAIL, type=ConfigEntryType.STRING, required=True),
    ConfigEntry(key=CONF_PASSWORD, type=ConfigEntryType.SECURE_STRING, required=True),
)


class ProfileLookupError(Exception):
    """Raised when the profiles of an account could not be fetched."""

    def __init__(self, reason: str) -> None:
        """
        Initialize the error.

        :param reason: Error slug (resolved from the provider's strings) shown on the form.
        """
        super().__init__(reason)
        self.reason = reason


async def run_setup(session: SetupSession) -> None:
    """
    Run the setup flow: collect the credentials, pick a profile and create the provider.

    :param session: The setup flow session used to interact with the user.
    """
    setup_data = dict(session.context.setup_data)
    # the device id is assigned by the server on the first login; until then a
    # random one identifies this Music Assistant instance towards the API
    device_id = str(setup_data.get(CONF_DEVICE_ID) or uuid.uuid4())
    errors: dict[str, str] | None = None
    while True:
        credentials = await session.form(
            [
                replace(entry, value=setup_data.get(entry.key, entry.value))
                for entry in _CREDENTIAL_ENTRIES
            ],
            step_id="user",
            errors=errors,
        )
        email = str(credentials[CONF_EMAIL])
        password = str(credentials[CONF_PASSWORD])
        try:
            profiles = await session.progress_until(
                fetch_profiles(session.mass, email, password, device_id),
                step_id="loading_profiles",
                text="loading_profiles",
                expires_in=60,
            )
        except ProfileLookupError as err:
            errors = {"base": err.reason}
            continue
        break

    pin_profiles = {str(profile["id"]) for profile in profiles if profile.get("pin_required")}
    profile_id = str(setup_data.get(CONF_PROFILE_ID) or "")
    # the profile the form asks the PIN of; without one it only lists the profiles, and
    # picking one submits it
    pin_profile = profile_id if profile_id in pin_profiles else None
    errors = None
    while True:
        selection = await session.form(
            _profile_entries(profiles, profile_id, pin_profile),
            step_id="profile",
            errors=errors,
            last_step=True,
        )
        errors = None
        profile_id = str(selection[CONF_PROFILE_ID])
        # a PIN that was typed before another profile was picked is not for that one
        pin = str(selection.get(CONF_PROFILE_PIN) or "") if profile_id == pin_profile else ""
        if profile_id in pin_profiles and not pin:
            pin_profile = profile_id
            continue
        values: dict[str, ConfigValueType] = {
            CONF_EMAIL: email,
            CONF_PASSWORD: password,
            CONF_PROFILE_ID: profile_id,
            CONF_PROFILE_PIN: pin,
            CONF_DEVICE_ID: device_id,
        }
        if device_serial := setup_data.get(CONF_DEVICE_SERIAL):
            values[CONF_DEVICE_SERIAL] = device_serial
        try:
            await session.finish(values)
            return
        except SetupFlowError as err:
            errors = {"base": err.translation_key or str(err)}
            asks_pin = profile_id in pin_profiles or err.translation_key == "pin_required"
            pin_profile = profile_id if asks_pin else None


async def fetch_profiles(
    mass: MusicAssistant, email: str, password: str, device_id: str
) -> list[dict[str, Any]]:
    """
    Fetch the profiles available on a 24six account.

    :param mass: MusicAssistant instance (for the HTTP session).
    :param email: Account email address.
    :param password: Account password.
    :param device_id: Device identifier for the API headers.
    """
    try:
        async with mass.http_session.post(
            f"{API_BASE_URL}/profile-list",
            headers=build_api_headers(device_id),
            json={"email": email, "password": password},
        ) as resp:
            if resp.status != 200:
                raise ProfileLookupError("login_failed")
            data: dict[str, Any] = await resp.json()
    except (aiohttp.ClientError, TimeoutError) as err:
        raise ProfileLookupError("connection_failed") from err

    profiles: list[dict[str, Any]] = [
        profile for profile in data.get("profiles") or [] if profile and profile.get("id")
    ]
    if not profiles:
        raise ProfileLookupError("no_profiles")
    return profiles


def _profile_entries(
    profiles: list[dict[str, Any]], selected_profile: str, pin_profile: str | None
) -> list[ConfigEntry]:
    """
    Build the form entries to choose a profile, with its PIN when one is asked.

    :param profiles: The profiles as returned by the API.
    :param selected_profile: The profile id that was selected before, if any.
    :param pin_profile: The profile id to ask the PIN of, if any.
    """
    options = [
        ConfigValueOption(title=str(profile.get("name") or profile["id"]), value=str(profile["id"]))
        for profile in profiles
    ]
    entries = [
        ConfigEntry(
            key=CONF_PROFILE_ID,
            type=ConfigEntryType.STRING,
            required=True,
            options=options,
            expanded_options=True,
            value=selected_profile
            if selected_profile in {option.value for option in options}
            else None,
        )
    ]
    if pin_profile is not None:
        entries.append(
            ConfigEntry(
                key=CONF_PROFILE_PIN,
                type=ConfigEntryType.SECURE_STRING,
                required=True,
                depends_on=CONF_PROFILE_ID,
                depends_on_value=pin_profile,
            )
        )
    return entries
