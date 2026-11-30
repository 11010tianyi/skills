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

## Verify

- Call user info and confirm the nickname and default drive id match the account.

- List the root and confirm the top level entries before you start a walk.
