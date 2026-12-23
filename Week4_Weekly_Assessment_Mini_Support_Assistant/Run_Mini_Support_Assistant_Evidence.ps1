param(
    [string]$BaseUrl = 'http://127.0.0.1:8000',
    [string]$OutputFolder = (Join-Path (Get-Location).Path 'submission_evidence')
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

$shots = Join-Path $OutputFolder 'screenshots'
New-Item -ItemType Directory -Force -Path $shots | Out-Null
$results = [System.Collections.Generic.List[object]]::new()

function ConvertTo-WrappedLines([string]$Text, [int]$MaxChars = 78) {
    $all = [System.Collections.Generic.List[string]]::new()
    foreach ($raw in ($Text -split "`r?`n")) {
        if ([string]::IsNullOrWhiteSpace($raw)) { $all.Add(''); continue }
        $line = $raw
        while ($line.Length -gt $MaxChars) {
            $cut = $line.LastIndexOf(' ', [Math]::Min($MaxChars, $line.Length - 1), [Math]::Min($MaxChars, $line.Length))
            if ($cut -lt 1) { $cut = $MaxChars }
            $all.Add($line.Substring(0, $cut))
            $line = $line.Substring($cut).TrimStart()
        }
        $all.Add($line)
    }
    return ,$all.ToArray()
}

function Save-ResultScreenshot([string]$Path, [string]$Title, [string]$Method, [string]$Endpoint, [string]$RequestText, [string]$ResponseText, [int]$StatusCode, [bool]$Success) {
    $fontTitle = [System.Drawing.Font]::new('Segoe UI', 19, [System.Drawing.FontStyle]::Bold)
    $font = [System.Drawing.Font]::new('Consolas', 10)
    $fontSmall = [System.Drawing.Font]::new('Segoe UI', 10)
    $brush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(35, 40, 48))
    $muted = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(90, 98, 108))
    $green = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(20, 120, 70))
    $red = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(180, 45, 45))
    $lines = [System.Collections.Generic.List[string]]::new()
    $lines.Add('REQUEST')
    $lines.AddRange([string[]](ConvertTo-WrappedLines $RequestText))
    $lines.Add('')
    $lines.Add('RESPONSE')
    $lines.AddRange([string[]](ConvertTo-WrappedLines $ResponseText))
    $height = [Math]::Max(440, 180 + ($lines.Count * 19))
    $bmp = [System.Drawing.Bitmap]::new(1100, $height)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.Clear([System.Drawing.Color]::White)
    $g.DrawString($Title, $fontTitle, $brush, 30, 24)
    $statusBrush = if ($Success) { $green } else { $red }
    $g.DrawString("$Method $Endpoint    HTTP $StatusCode    " + $(if ($Success) { 'PASS' } else { 'FAIL' }), $fontSmall, $statusBrush, 32, 66)
    $g.DrawString("Captured: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')", $fontSmall, $muted, 32, 91)
    $y = 125
    foreach ($line in $lines) {
        $g.DrawString($line, $font, $brush, 32, $y)
        $y += 19
    }
    $bmp.Save($Path, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    $fontTitle.Dispose(); $font.Dispose(); $fontSmall.Dispose()
    $brush.Dispose(); $muted.Dispose(); $green.Dispose(); $red.Dispose()
}

function Invoke-ApiTest([string]$Name, [string]$Method, [string]$Path, $Body = $null) {
    $uri = "$BaseUrl$Path"
    $requestText = if ($null -eq $Body) { '(no request body)' } else { $Body | ConvertTo-Json -Depth 10 }
    $status = 0
    $responseText = ''
    $ok = $false
    try {
        if ($Method -eq 'GET') {
            $response = Invoke-WebRequest -Uri $uri -Method Get -UseBasicParsing
        } else {
            $json = $Body | ConvertTo-Json -Depth 10
            $response = Invoke-WebRequest -Uri $uri -Method Post -ContentType 'application/json' -Body $json -UseBasicParsing
        }
        $status = [int]$response.StatusCode
        $responseText = $response.Content
        $ok = ($status -ge 200 -and $status -lt 300)
    } catch {
        $responseText = $_.Exception.Message
        try {
            if ($_.Exception.Response) {
                $status = [int]$_.Exception.Response.StatusCode
                $stream = $_.Exception.Response.GetResponseStream()
                if ($stream) {
                    $reader = [System.IO.StreamReader]::new($stream)
                    $responseText = $reader.ReadToEnd()
                    $reader.Dispose(); $stream.Dispose()
                }
            }
        } catch {}
    }
    try { $pretty = ($responseText | ConvertFrom-Json | ConvertTo-Json -Depth 10) } catch { $pretty = $responseText }
    $file = ($Name -replace '[^a-zA-Z0-9_-]', '_') + '.png'
    Save-ResultScreenshot -Path (Join-Path $shots $file) -Title $Name -Method $Method -Endpoint $Path -RequestText $requestText -ResponseText $pretty -StatusCode $status -Success $ok
    $results.Add([pscustomobject]@{ Test=$Name; Method=$Method; Endpoint=$Path; StatusCode=$status; Passed=$ok; Request=$requestText; Response=$pretty })
    Write-Host ("{0,-12} {1} {2,-12} HTTP {3}" -f $Name, $Method, $Path, $status) -ForegroundColor $(if ($ok) { 'Green' } else { 'Red' })
}

Write-Host "Testing Mini Support Assistant API at $BaseUrl" -ForegroundColor Cyan
try { Invoke-ApiTest 'Health' 'GET' '/health' } catch { Write-Warning $_ }
Invoke-ApiTest 'Ask' 'POST' '/ask' @{ question = 'What are the office working hours?' }
Invoke-ApiTest 'Classify' 'POST' '/classify' @{ ticket = 'I was charged twice for my monthly subscription. Please refund the duplicate payment.'; version = 'v1' }
Invoke-ApiTest 'Extract' 'POST' '/extract' @{ question = 'Extract the customer name, invoice number, invoice date, and total amount from: Invoice INV-204 from Sri Traders dated 12 March 2026 for Rs. 45,000.' }
Invoke-ApiTest 'Chat' 'POST' '/chat' @{ message = 'Hello, I need help with my support request.'; session_id = 'evidence-session-001' }

$results | ConvertTo-Json -Depth 10 | Set-Content -Encoding UTF8 (Join-Path $OutputFolder 'api_test_results.json')
$passed = @($results | Where-Object Passed).Count
$total = $results.Count
$summary = @("Mini Support Assistant API - Test Summary", "Date: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')", "Base URL: $BaseUrl", "Passed: $passed / $total", "", ($results | ForEach-Object { "{0}: {1} {2} -> HTTP {3} ({4})" -f $_.Test, $_.Method, $_.Endpoint, $_.StatusCode, $(if ($_.Passed) { 'PASS' } else { 'FAIL' }) }))
$summary | Set-Content -Encoding UTF8 (Join-Path $OutputFolder 'test_summary.txt')
Write-Host "`nEvidence saved to: $OutputFolder" -ForegroundColor Cyan
Write-Host "Screenshots: $shots" -ForegroundColor Cyan
Write-Host "Passed: $passed / $total" -ForegroundColor $(if ($passed -eq $total) { 'Green' } else { 'Yellow' })
