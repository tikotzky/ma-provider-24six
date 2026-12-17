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

You need Music Assistant 2.11 or newer, an administrator login for it, and a 24six account.

1. In Music Assistant, open **Settings** and choose **Marketplace**.

   <img src="docs/images/1-settings.png" alt="The settings page, with the Marketplace at the top" width="700">

2. Scroll down to **Enable the community catalog** and choose **Enable**. If you have already
   enabled it, go on to step 4.

   <img src="docs/images/2-enable-catalog.png" alt="The banner that enables the community catalog" width="700">

3. Read what the community catalog is, then choose **Enable** again.

   <img src="docs/images/3-confirm-catalog.png" alt="The confirmation to enable the community catalog" width="480">

4. Search for **24six** in the Marketplace and choose **Add**.

   <img src="docs/images/4-find-24six.png" alt="24six in the search results of the Marketplace" width="700">

5. Music Assistant tells you that the provider comes from the community. Choose **Continue** to
   install it.

   <img src="docs/images/5-community-notice.png" alt="The notice that 24six comes from the community" width="480">

6. Enter the email address and password of your 24six account and choose **Next**.

   <img src="docs/images/6-sign-in.png" alt="The form to sign in to 24six" width="480">

7. Pick the profile to use. Its library and listening history are the ones that are synced.

   <img src="docs/images/7-profile.png" alt="The profiles of the 24six account" width="480">

   If the profile has a PIN, enter it and choose **Finish**. Otherwise, setup finishes right away.

   <img src="docs/images/8-pin.png" alt="The PIN field below the chosen profile" width="480">

8. Choose **Done**. Music Assistant imports your 24six library in the background, which can take a
   while the first time.

   <img src="docs/images/9-done.png" alt="The message that 24six is set up" width="480">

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
