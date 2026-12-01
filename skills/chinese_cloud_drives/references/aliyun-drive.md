# Aliyun Drive

## Status

- The official OAuth route is dead because personal developer applications were paused on 2025-07-01.

- The working route is the user web refresh token calling the personal API directly with no third party relay.

## Get the refresh token

- Open Aliyun Drive in the browser and log in.

- Open DevTools console on that page and run the one liner that copies the refresh token from local storage.

- In Edge the local storage panel sits under the application tab.

- Paste the token as text and never copy one from a screenshot.

## Call the personal API

- Call `api.aliyundrive.com` only and never `openapi.alipan.com`, which rejects a personal token with invalid appId.

- Use `POST /v2/user/get` for user info and `POST /v2/file/list` for listings with parent file id, limit and marker pagination.

- The `/adrive/v1.0/...` paths do not exist on the personal host.

## Handle tokens

- The access token lasts 7200 seconds and the client refreshes it automatically.

- The refresh token rotates on every exchange, so save the new one back to token.json with mode 600 after each refresh.

- The refresh token has no documented fixed expiry and stays valid until a password change or a logout.

- Ask the user for a fresh refresh token from browser local storage when a call reports the token invalid.

## Upload

- Upload works: `client.py upload <local-path> --parent root --drive-id <id>` (file/create, then PUT the part to the pre-signed OSS URL, then file/complete).

- The PUT must go through curl, not urllib. urllib's PUT to the OSS upload URL is reset by the egress proxy (`SSLEOFError`, also seen as a ~122 s timeout); the same PUT through `curl -T` completes. Verified 2026-12-01 with a 4.0 MB README: SHA1 matched the local file exactly.

## Download

- Get a signed URL with `client.py download-url --file-id <id>`, then download with curl. The URL carries `x-oss-additional-headers=referer`, so the request MUST send `Referer: https://www.aliyundrive.com/` exactly — no Referer gives OSS 400, `alipan.com` or a longer path gives 403. Verified 2026-12-01: HTTP 200, byte size matches, valid JPEG.

## Verify

- Call user info and confirm the nickname and default drive id match the account.

- List the root and confirm the top level entries before you start a walk.
