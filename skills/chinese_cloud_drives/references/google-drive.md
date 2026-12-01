# Google Drive

## Status

- Google Drive is connected through the `hatch_gws_cli` Google Workspace CLI (Drive API), read and write. No separate OAuth setup is needed; the CLI already carries the user's Google authorization.

- There is no per-drive connector doc for it in the agent environment; the walk and index scripts live in `~/workspace/custom-connectors/custom.gdrive/`.

## List and walk

- List a folder with `hatch_gws_cli drive files list --params '{"q":"<parent-id> in parents and trashed = false","fields":"files(id,name,mimeType,size,modifiedTime,parents)","pageSize":1000}'`. Use the Drive root id from the user's own Drive (shown as 我的云端硬盘）; never hard-code a real id into the skill.

- Walk recursively with `bin/walk.py` in the custom.gdrive connector dir (BFS over parent queries, writes `gdrive-lsjson.json`). A full walk of ~140 files takes under a minute.

- Build the index with `bin/build_readme.py` (writes `README-Google Drive.md` and `tree.json`).

## Organize

- Never leave loose files in the root. New uploads go into a proper folder first; the user set this rule on 2026-12-01.

- The drive index READMEs for all six drives live in the user's 网盘索引 folder. Upload a new index there with `parents` set to that folder's id (look it up in the user's Drive, never hard-code it), never to the root.

- Moving a file into a folder is a metadata update: `hatch_gws_cli drive files update --params '{"fileId":"<id>","addParents":"<folder-id>","removeParents":"<root-id>","fields":"id,name,parents"}'`. Deleting a file is permanent (`drive files delete`); it does not move to trash.

## Verify

- After organizing, list the root and confirm it contains only folders (0 loose files).

- After uploading an index, list the 网盘索引 folder and confirm the file is there with the right size.
