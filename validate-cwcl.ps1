$ErrorActionPreference = "Stop"
$LegacyFiles = @(
    "index.html", "civilization-os.html", "ai9901-insider-report.html",
    "ai9901.html", "altar-guide.html", "ch12_auto_verification_board.html",
    "civilization-christ.html", "civilization-lite.html", "transcendence.html"
)

$StagedFiles = git diff --cached --name-only --diff-filter=ACM | Where-Object { $_ -like "*.html" -and ($_ -notin $LegacyFiles) }
$HasError = $false

foreach ($filePath in $StagedFiles) {
    if (-not (Test-Path $filePath)) { continue }
    $bytes = [System.IO.File]::ReadAllBytes((Resolve-Path $filePath))
    if ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) {
        Write-Host "[FAIL] $filePath contains UTF-8 BOM." -ForegroundColor Red
        $HasError = $true
    }
    $content = [System.IO.File]::ReadAllText((Resolve-Path $filePath), [System.Text.Encoding]::UTF8)
    $requiredTokens = @("--bg-paper: #FAF8F5", "max-width: 720px", "id=`"progress-bar`"", "class=`"epistemic-box`"", "class=`"source-badge`"")
    foreach ($token in $requiredTokens) {
        if ($content -notmatch [regex]::Escape($token)) {
            Write-Host "[FAIL] $filePath missing CWCL-STANDARD token: $token" -ForegroundColor Red
            $HasError = $true
        }
    }
}

if ($HasError) { exit 1 }
Write-Host "[PASS] Staged CWCL essays comply with CWCL-STANDARD v1.0." -ForegroundColor Green
exit 0