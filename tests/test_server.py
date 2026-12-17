"""Tests of the provider, loaded by a real server."""

import json
from pathlib import Path
from unittest.mock import patch

from music_assistant_models.enums import FlowStepType, ProviderTier

from music_assistant import providers
from music_assistant.mass import MusicAssistant
from music_assistant.models.music_provider import MusicProvider
from music_assistant.testing import full_mass_context
from tests import DOMAIN, REPOSITORY
from twentyfour_six.constants import CONF_EMAIL, CONF_PASSWORD, CONF_PROFILE_ID

INSTANCE_ID = f"{DOMAIN}--stored"


async def test_provider_loads(mass: MusicAssistant) -> None:
    """The server loads the provider from this repository as a community provider."""
    assert mass.get_provider_manifest(DOMAIN).tier == ProviderTier.COMMUNITY


async def test_setup_asks_for_the_account(mass: MusicAssistant) -> None:
    """Adding the provider starts with the form for the 24six account."""
    step = await mass.config.setup_provider(DOMAIN)
    assert step.type == FlowStepType.FORM
    assert step.step_id == "user"


async def test_stored_settings_are_kept(tmp_path: Path) -> None:
    """Settings stored by a server that shipped the provider itself load as they are."""
    settings = {
        "providers": {
            INSTANCE_ID: {
                "type": "music",
                "domain": DOMAIN,
                "instance_id": INSTANCE_ID,
                "enabled": True,
                "name": None,
                "default_name": "24six",
                "last_error": None,
                "values": {},
                "setup_data": {
                    CONF_EMAIL: "user@example.com",
                    CONF_PASSWORD: "secret",
                    CONF_PROFILE_ID: "1",
                },
            }
        }
    }
    data = tmp_path / "data"
    data.mkdir()
    (data / "settings.json").write_text(json.dumps(settings), encoding="utf-8")
    # the server imports the provider as a module of its own providers package
    with (
        patch.object(providers, "__path__", [*providers.__path__, str(REPOSITORY)]),
        patch(
            f"music_assistant.providers.{DOMAIN}.api_client.TwentyFourSixAPIClient.ensure_logged_in"
        ) as login,
    ):
        async with full_mass_context(tmp_path, dev_providers_paths=(REPOSITORY,)) as mass:
            provider = mass.get_provider(INSTANCE_ID)
            assert isinstance(provider, MusicProvider)
            assert provider.get_setup_value(CONF_EMAIL) == "user@example.com"
            login.assert_awaited()
