# Publish DriveLens after owner approval

These commands are instructions only. Preparation initialized `main` but did
not stage files, create a commit, configure a remote, or publish anything.

First review `README.md`, `RELEASE_REPORT.md`, `THIRD_PARTY_NOTICES.md`, and
`LICENSING.md`. The remaining source-code license decision and fresh-install
limitation are documented there. If adding a license or changing release files,
review them and update `PUBLICATION_FILES.txt` before staging.

The following PowerShell commands publish a **new** GitHub repository named
`DriveLens` under the account authenticated in GitHub CLI. They require Git and
GitHub CLI. If that repository name is already used, stop and choose another
name; these commands are not a procedure for replacing an existing repository.

```powershell
Set-Location -LiteralPath 'C:\Users\宋易\Documents\Codex\2026-12-01\new-chat-2\drivelens-public-release'
$ErrorActionPreference = 'Stop'

# Read-only review: branch should be main; no remote or commits should exist.
git status --short --branch
git remote -v
Get-Content -LiteralPath '.\PUBLICATION_FILES.txt'

# Authenticate the GitHub CLI if needed, then confirm the correct account.
gh auth status
# Run gh auth login separately if the preceding check says sign-in is required.

# After approving the reviewed contents, stage only the explicit allowlist.
$releaseFiles = @(Get-Content -LiteralPath '.\PUBLICATION_FILES.txt' |
    Where-Object { $_ -and -not $_.StartsWith('#') })
git add -- $releaseFiles
if ($LASTEXITCODE -ne 0) { throw 'Staging failed; stop and inspect.' }
git diff --cached --check
if ($LASTEXITCODE -ne 0) { throw 'Diff check failed; stop and inspect.' }
git diff --cached --stat
git diff --cached

# Continue only after reviewing the staged diff.
git commit -m 'Prepare DriveLens public research platform release'
if ($LASTEXITCODE -ne 0) { throw 'Commit failed; stop and inspect.' }

# This creates a PUBLIC repository and pushes the new main history.
gh repo create DriveLens --public --source . --remote origin --push
if ($LASTEXITCODE -ne 0) { throw 'GitHub publication failed; inspect before retrying.' }
git status --short --branch
git remote -v
```

To validate again using the local ignored environment:

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m streamlit run app.py
```

In this managed session, temporary-directory ACLs required a validation-only
harness; see `RELEASE_REPORT.md`. The commands above are the standard local
commands, not a claim that the sandbox-specific ACL issue has disappeared.

For a fresh machine, install Python 3.12 and follow the README installation
steps. Confirm that the pinned distributions are obtainable from your package
index; a successful fresh index install has not yet been demonstrated here.
