# OneDrive

## Status

- The Muse built-in OAuth link does not work: Microsoft returns `unauthorized_client` (that client is not enabled for consumer accounts).

- The working route is rclone with its own public Microsoft app, calling the Microsoft Graph API.

- rclone binary lives at `~/workspace/rclone/rclone` (v1.76.0); the config lives at `~/.config/rclone/rclone.conf` (mode 600).

## Authorize (read-only by default)

- Build the authorize URL with rclone's public client id `b15665d9-eda6-4092-8539-0eec376afd59`, redirect `http://localhost:53682/`, and scope `Files.Read offline_access` (read-only). The user opens it in a browser, signs in, and lands on a localhost page that fails to load — that is expected; the code is in the address bar.

- Send the link as a full URL inside a code block (the user's Android client cannot tap link cards; long-press copy works).

- The user copies the full redirect URL back as text. Never transcribe a code from a screenshot.

- The authorization code is single-use and expires in a few minutes. Exchange it immediately; a stale code returns `AADSTS70000` (code expired).

- Do not use `rclone authorize` interactive stdin to feed the code: a backgrounded exec session cannot deliver input to the child process, so it hangs at "Waiting for code..." forever. Exchange the code with curl instead.

## Exchange the code for a token

- `POST https://login.microsoftonline.com/common/oauth2/v2.0/token` with `client_id`, `client_secret`, `grant_type=authorization_code`, `code`, and `redirect_uri=http://localhost:53682/`. Use curl with `--data-urlencode "code@<file>"` so special characters in the code are handled (URL-decode `%XX` sequences first).

- The exchange requires a client_secret. rclone's app is a confidential client, so a code-only exchange fails with `AADSTS70002` (must include client_secret). The device code flow also fails (`AADSTS70002`, client must be marked mobile), so do not use it.

- The secret is stored encrypted in rclone's source (`rcloneEncryptedClientSecret` in `backend/onedrive/onedrive.go`). It is AES-256-CTR under rclone's published obscure key (`fs/config/obscure/obscure.go`): base64url-decode the value, split the first 16 bytes as IV, decrypt the rest with AES-256-CTR using that key. Never write the revealed secret into a skill, a doc, or a chat message — keep it in the local rclone config only.

- Do not use the UUID that sits next to the client id in the binary as the secret: that is the secret *ID*, and exchanging with it fails with `AADSTS7000215` (invalid client secret, secret value not secret ID).

- A successful exchange returns HTTP 200 with `access_token`, `refresh_token`, `scope`, and `expires_in` (3599 seconds). Save the token JSON, then write the rclone config.

## Write the rclone config

- Config section `[onedrive]`: `type = onedrive`, `client_id` (rclone's public id above), `client_secret` (the revealed value), `token = {"access_token": "...", "token_type": "Bearer", "refresh_token": "...", "expiry": "<RFC3339>"}`, `drive_type = personal`, `drive_id = <id>`.

- Get the drive id from the Graph API: `GET https://graph.microsoft.com/v1.0/me/drive?$select=id,driveType,owner,quota` with the access token. Without `drive_id`, `rclone lsd` fails with `unable to get drive_id and drive_type`.

- rclone refreshes the access token automatically from the refresh token, so no manual renewal is needed. The refresh token dies on a password change or a logout elsewhere; then re-authorize from scratch.

- Verify with a live call: `rclone lsd onedrive:` and a root listing, then a recursive scan.

## Scan and index

- Full recursive scan: `rclone lsjson onedrive: --recursive --no-mimetype > onedrive-lsjson.json`, then build `tree.json` and `README-OneDrive.md` the same way as the other drives.

- Exclude the Personal Vault from the scan: `--exclude "个人保管库/**"`. It is locked and the API cannot list it (`invalidRequest: invalidResourceId: ObjectHandle is Invalid`); the root listing shows it as 0 bytes and its contents are unknown.

## Switch from read-only to read-write

- The default scope above is read-only (`Files.Read`), so writes are rejected. To make the drive writable, re-authorize with the wider scope and replace the token:

1. Build the same authorize URL but with scope `Files.ReadWrite offline_access` instead of `Files.Read offline_access`.
2. The user opens it, signs in, and pastes back the fresh redirect URL.
3. Exchange the new code with curl exactly as above (same client id, same client secret, same redirect URI). The new token carries the wider scope.
4. Overwrite the `token` line in `~/.config/rclone/rclone.conf` with the new token JSON (keep `client_id`, `client_secret`, `drive_id`, `drive_type` as they are).
5. Verify the write works before reporting success: upload a small test file (`rclone copy <local file> onedrive:/`), list it, then delete it (`rclone deletefile onedrive:/<name>`).

- The Personal Vault stays unwritable through the API even with the wider scope (it is locked); write only outside it.

- Read-only is the safer default. Only switch to read-write when the user asks for a write, and say so in the reply when the switch is done.
