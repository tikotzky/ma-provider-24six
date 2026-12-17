# 24six for Music Assistant

A community provider that plays music, podcasts and radio from [24six](https://24six.app) in
[Music Assistant](https://music-assistant.io), with your own 24six account.

This is an unofficial provider. It is not made or supported by 24six, and it uses the API of the
24six app, which can change or stop working at any time. Using it can be against the terms of the
service and is at your own risk.

## What it does

- Syncs your 24six artists, albums, tracks, playlists and podcasts, and edits your library,
  favorites and playlists.
- Searches and browses 24six, including its categories, stories and radio stations.
- Shows the 24six home rows as recommendations, and finds similar tracks and artists.
- Reports what you play back to 24six, as the app does, so your listening history stays complete.

## Install

It needs Music Assistant 2.11 or newer. Once the provider is listed in the
[community catalog](https://github.com/music-assistant/community-catalog), an administrator turns
on the community catalog in the Marketplace of Music Assistant and installs **24six** from there.
Sign in with the email address and password of your 24six account, then choose a profile.

## Help

Open an issue in this repository. The Music Assistant project does not support this provider.

## Develop

You need [uv](https://docs.astral.sh/uv/) and ffmpeg 8 or newer.

```sh
uv sync
uv run pre-commit install
scripts/run.sh                     # a server with the provider on http://localhost:8095
uv run pytest
uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run codespell
```

To develop against another release of the server, run
`uv run python scripts/server_pin.py 2.11.0`, then `uv lock`.

To release, publish a GitHub release (not a pre-release) whose tag is the version, such as
`v1.0.0`. The community catalog picks it up by itself.

## Licence

Apache-2.0.
