# Chinese Cloud Drives

## Pick the working route first

- Check the official route first and expect it to be dead for personal use on all three drives.

- Use the unofficial route that already works for each drive instead of fighting the official one.

- Read the matching reference file before you touch a drive.

- Keep every credential local and never put one in the skill or in a shared file.

## Keep credentials local

- Store each credential in its own file under that drive connector directory with mode 600.

- Never write a token, cookie, secret or password into a skill, a doc, a Notion page, a shared file or a chat message that repeats it.

- Ask the user to paste tokens as text and never copy one from a screenshot.

- Treat a pasted token as single use when the provider says so and do not run the same exchange twice.

- Replace an expired credential by asking the user for a fresh one and overwriting the same local file.

## Connect 115

- Use the cookie route because the official open platform stopped accepting new apps.

- Log in with a QR code through the 115driver CLI and keep the cookie in config.toml with mode 600.

- Expect the web API to drop connections and retry each call with backoff instead of treating a failure as a missing directory.

- Read [115](references/115.md) for the exact commands and the walk pattern.

## Connect Aliyun Drive

- Use the user web refresh token because the official route stopped accepting personal developers.

- Call the personal API host and never the open platform host.

- Save the rotated refresh token back to token.json with mode 600 after every exchange.

- Read [Aliyun Drive](references/aliyun-drive.md) for the exact commands and the token steps.

## Connect Baidu Netdisk

- Default to the BDUSS route and keep the OAuth route as the fallback.

- Take the BDUSS from the browser cookie panel and save it to bduss.txt with mode 600.

- Call the xpan file API with the BDUSS cookie for listing. For downloads use the PCS direct endpoint at d.pcs.baidu.com with BDUSS alone (see references/baidu-netdisk.md); never call the PCS list API at pcs.baidu.com with BDUSS alone.

- Fall back to the OAuth authorization code flow only when BDUSS stops working.

- Read [Baidu Netdisk](references/baidu-netdisk.md) for both routes in full.

## Connect OneDrive

- Use rclone with its own public Microsoft app, because the Muse built-in OAuth link is rejected for consumer accounts.

- Authorize read-only by default (scope `Files.Read offline_access`). Exchange the code with curl, never through `rclone authorize` interactive stdin.

- The exchange needs rclone's embedded client secret, decoded with the published obscure algorithm. Never write the revealed secret into the skill or a shared file.

- To make the drive writable, re-authorize with scope `Files.ReadWrite offline_access` and replace the token in the rclone config, then verify with a test upload and delete.

- Read [OneDrive](references/onedrive.md) for the exact commands, the secret handling, and the read-write switch.

## Connect Jianguoyun (Nutstore)

- Use WebDAV at `dav.jianguoyun.com/dav/` with the account email plus an app-specific password the user generates in the web app.

- Save the password to credentials.json with mode 600 and a matching .netrc file for curl.

- Use curl for PROPFIND, never Python urllib, which times out through the egress proxy.

- Depth: infinity is not supported, so walk one directory at a time; a deeply nested drive takes about 15 minutes.

- Write access works (PUT, MKCOL, DELETE), but you cannot create a file directly at the root and cannot delete a top-level folder. README index files go inside `我的坚果云` by user decision.

- Read [Jianguoyun](references/jianguoyun.md) for the exact commands, the encoding pitfall, and the write limits.

## Connect Google Drive

- Use the `hatch_gws_cli` Google Workspace CLI (Drive API), which already carries the user's Google authorization. No separate OAuth setup is needed.

- Walk recursively with the script in the custom.gdrive connector dir, and build the index the same way as the other drives.

- Never leave loose files in the root. New uploads go into a proper folder first, and the six drive index READMEs live in the 网盘索引 folder.

- Read [Google Drive](references/google-drive.md) for the exact commands, the organization rule, and the verification steps.

## Build the README index

- Walk each drive recursively and save tree.json beside the connector before you write the README.

- Write one README per drive with generation time, account, totals, a top level map, the full tree capped at 100 entries per directory and the largest files.

- Mark a directory you cannot finish as pending indexing and move on instead of blocking the whole index.

- Put the README back into the drive root when the drive has free space and keep a copy locally and in Google Drive.

- Skip the upload back when the drive is full and keep the README local plus Drive only.

## Verify before you report

- Run a live read such as user info and a root listing after every connection change and report only what the live call returned.

- Compare the totals in tree.json with the live counts before you say a walk is done.

- Say which directories are still pending indexing instead of calling the index complete.

- Report a token as expired only after a live call returns the provider expiry error.

## Available connectors

- **115**: cookie login and file listing through the 115driver CLI (connector doc lives in the agent environment).

- **Aliyun Drive**: personal API calls with the web refresh token (connector doc lives in the agent environment).

- **Baidu Netdisk**: xpan file calls with BDUSS or OAuth (connector doc lives in the agent environment).

- **OneDrive**: rclone plus Microsoft Graph OAuth, read-only by default with a documented read-write switch (connector doc lives in the agent environment).

- **Jianguoyun (Nutstore)**: WebDAV with an app-specific password, read and write (connector doc lives in the agent environment).

- **Google Drive**: Google Drive API through `hatch_gws_cli`, read and write, with a no-loose-files-in-root rule (connector scripts live in the agent environment).

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with the custom-connector-setup skill, or build a custom connector.

## Alternatives for better results

- Index the top level first so the README is useful early and fill deep directories lazily on demand.

- Ask the user for a fresh credential at once when the stored one expires instead of retrying the failed call.

- Offer the official review path when a rate limit is the only blocker and the user is willing to wait for approval.
