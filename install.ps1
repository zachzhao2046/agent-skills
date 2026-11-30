# Install agent skills from this collection.
#
#   pwsh ./install.ps1                                  -> ~/.agents/skills
#   pwsh ./install.ps1 -Target ~/.claude/skills         -> Claude Code
#   pwsh ./install.ps1 -Only discuss                    -> one skill only
param(
    [string]$Target = $(if ($env:USERPROFILE) { Join-Path $env:USERPROFILE '.agents\skills' } else { './skills' }),
    [string]$Only
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$manifest = Get-Content (Join-Path $root 'skills.json') -Raw -Encoding UTF8 | ConvertFrom-Json

New-Item -ItemType Directory -Force -Path $Target | Out-Null
Write-Host "target: $Target"

foreach ($skill in $manifest.skills) {
    if ($Only -and $skill.name -ne $Only) { continue }

    $dest = Join-Path $Target $skill.name
    if (Test-Path (Join-Path $dest '.git')) {
        Write-Host "update $($skill.name)"
        git -C $dest pull --ff-only
    } elseif (Test-Path $dest) {
        Write-Host "skip $($skill.name) - $dest exists and is not a git checkout"
    } else {
        Write-Host "clone $($skill.name)"
        git clone --depth 1 $skill.repo $dest
    }
}

Write-Host 'done.'
