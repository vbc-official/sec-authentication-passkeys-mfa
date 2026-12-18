<#
.SYNOPSIS
PowerShell runner for standalone skill repository sec-authentication-passkeys-mfa.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/sec-authentication-passkeys-mfa'
)

$ErrorActionPreference = 'Stop'
$SkillId = '153'
$SkillSlug = 'sec-authentication-passkeys-mfa'
$RepoUrl = 'https://github.com/vbc-official/sec-authentication-passkeys-mfa.git'

$RequiredInputs = @(
    @{ Field = 'Relying Party Origin & ID'; Detail = 'Exact domain (rpId) and allowed HTTPS origins for WebAuthn ceremonies.' },
    @{ Field = 'User & Credential Schema'; Detail = 'Database tables or identity provider model for users, credentials, and MFA factors.' },
    @{ Field = 'Session Architecture'; Detail = 'Cookie-based sessions or short-lived access/refresh tokens with revocation support.' },
    @{ Field = 'Recovery Policy'; Detail = 'Requirements for backup MFA factors, recovery codes, and support-assisted reset.' }
)
$Checklist = @(
    'Server-side WebAuthn registration and assertion verification endpoints with strict rpId/origin checks.',
    'Encrypted TOTP enrollment/verification module with replay-window tracking and hashed single-use recovery codes.',
    'Step-up authentication middleware for sensitive account mutations.',
    'Automated test suite covering challenge replay, wrong origin, invalid TOTP, and recovery code consumption.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Modern Passwordless Auth with WebAuthn Passkeys and TOTP MFA'
            Category = 'Cybersecurity & AppSec'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
