# Jianguoyun (Nutstore)

## Status

- Jianguoyun supports WebDAV at `https://dav.jianguoyun.com/dav/`, authenticated with the account email plus an app-specific password (HTTP Basic).

- There is no official open API route for personal use; WebDAV is the working route.

- The client lives in the agent environment (`bin/webdav.py`); the skill only documents the method.

## Get the app password

- The user generates it in the Jianguoyun web app: account settings, security, app password.

- Ask for the password as text and never copy one from a screenshot.

- Save it to `credentials.json` with mode 600 next to the connector, together with the server URL and the account email. Also write a `.netrc` file (mode 600) with the same credential for curl.

- The app password has no fixed expiry; it dies on a password change or a logout elsewhere. Ask the user to generate a fresh one when calls start failing with 401.

## List and walk

- Use curl for PROPFIND, never Python urllib: urllib times out through the egress proxy (60 seconds, no response), while curl answers in about 1.5 seconds.

- `PROPFIND` with `Depth: 1` and a propfind body asking for `displayname`, `getcontentlength`, `resourcetype`, and `getlastmodified`. Parse the `d:multistatus` XML; a `d:collection` resourcetype marks a directory.

- Depth: infinity is not supported (the server treats it as Depth: 1), so walk one directory at a time. A drive with hundreds of nested directories takes about 15 minutes.

- Decode each `d:href` with repeated unquoting until stable: the server double-encodes some filenames, and a single unquote leaves `%XX` sequences in the path. A filename with a literal `%` is unaffected by unquoting (it is not a valid `%XX` sequence).

## Write

- Write access is real and was verified by test: PUT (upload), MKCOL (create folder), and DELETE (file or folder) all work.

- Two limits:
  - You cannot create a file directly at the root (`PUT /dav/<file>` returns 404). Write inside an existing folder instead (for example `我的坚果云`).
  - You cannot delete a top-level folder at the root (`DELETE /dav/<folder>` returns 403). Deleting a subfolder inside a folder works.

- README index files go inside `我的坚果云` by user decision, not at the root.

## Verify

- List the root and confirm the top-level folders before you start a walk.

- After a write test, delete the test file and folder and confirm the listing is clean. If a test folder was created at the root, it cannot be removed through WebDAV; tell the user to delete it in the web app or client.
