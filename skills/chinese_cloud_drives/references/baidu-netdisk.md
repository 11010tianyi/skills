# Baidu Netdisk

## Two routes

- Default to the BDUSS route and keep the OAuth route as the fallback.

- Both routes were verified working on 2026-11-30.

## Default route with BDUSS

- Open Baidu in the browser and log in.

- Open DevTools, go to the application tab, then storage, then cookies, then the baidu.com entry, and copy the value of the BDUSS cookie.

- BDUSS is HttpOnly, so the console `document.cookie` call will not show it, and only the cookie panel works.

- Save the value to bduss.txt with mode 600 and never paste it into a shared file.

- Call `https://pan.baidu.com/rest/2.0/xpan/file?method=list` with the BDUSS cookie, a browser User-Agent and a Referer of the disk home page.

- The route works for the root and for subdirectories, has no 30 day expiry and has no hourly call cap.

- BDUSS dies on a password change or a logout, then ask the user for a fresh one the same way.

## BDUSS limits

- The PCS API at pcs.baidu.com fails with error 31030 and message pcs token not exist when called with BDUSS alone. But the PCS *download* endpoint works with BDUSS alone: `GET https://d.pcs.baidu.com/rest/2.0/pcs/file?method=download&app_id=250528&path=<urlencoded path>` with Cookie `BDUSS=...` and User-Agent `pan.baidu.com` (verified 2026-11-30: HTTP 200, byte-identical file). Use this for downloads; no OAuth token is needed.

- The xpan filemetas endpoint (`/xpan/multimedia`, used to fetch a dlink) does NOT work with BDUSS: it returns errno 9019 "need verify". It only works with the OAuth token. Prefer the PCS direct download above and skip filemetas entirely.

- The disk home page redirects to the login page with BDUSS alone.

- Only the xpan file API accepts BDUSS by itself, which is enough for listing and indexing.

## Fallback route with OAuth

- Create the app at the open platform console with authorization code mode and scopes basic and netdisk.

- Open the authorize URL with redirect_uri set to oob and copy the code from the page.

- The code is valid for 10 minutes and for one use only.

- Exchange it with a POST to `https://openapi.baidu.com/oauth/2.0/token` from the browser console, because a direct POST from a virtual machine is blocked by the egress proxy with 502 refresh rejected.

- Send the token as the access_token query parameter and never as a Bearer header, which the API rejects.

- Send a browser User-Agent because the edge blocks the Python default User-Agent with 403 error 1010.

- The access token lasts 30 days and the refresh token lasts 10 years.

- Never store the SecretKey in a plain file and never repeat a token value in chat.

## OAuth pitfalls

- A hosted OAuth exchange can return tokens that the file API rejects with errno 20017, so verify every token with a live user info call before you trust it.

- Hundreds of repeated exchange attempts trigger a security policy error that clears after a few minutes of no attempts, so run each exchange once.

- The console `copy()` helper does not exist in that Edge console, so show the result with `alert()` instead.

- Never transcribe a token from a screenshot because one wrong character invalidates it, and always ask for the text version.

- The refresh endpoint on pan.baidu.com does not accept a refresh token issued by the openapi flow and returns errno 20037, so do not mix the two token systems.

## Quota and rate limit

- Check quota with `GET https://pan.baidu.com/api/quota`, which returns total, used and free.

- Free 0 means the disk is full, so keep the README local plus Google Drive only and never attempt an upload back.

- An unreviewed app is capped near 10 calls per hour per endpoint, which the BDUSS route does not have.
