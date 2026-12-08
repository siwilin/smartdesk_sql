# Local-only review. Password entry is masked, requested once, and never persisted.
param([string]$PsqlPath = '')
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$projectRoot = Split-Path -Parent $PSScriptRoot
$psqlPath = $PsqlPath
if (-not $psqlPath) {
    $installedCommand = Get-Command psql.exe -ErrorAction SilentlyContinue
    if ($installedCommand) { $psqlPath = $installedCommand.Source }
    elseif (Test-Path -LiteralPath 'C:\Program Files\PostgreSQL\18\bin\psql.exe') { $psqlPath = 'C:\Program Files\PostgreSQL\18\bin\psql.exe' }
}
if (-not (Test-Path -LiteralPath $psqlPath)) { throw 'Installed psql executable not found.' }
$runId = [guid]::NewGuid().ToString('N')
$startedAt = [DateTime]::UtcNow.ToString('o')
$baseOutput = Join-Path $projectRoot 'results/local/postgres'
$outputDirectory = Join-Path $baseOutput "runs/$runId"
New-Item -ItemType Directory -Force -Path $outputDirectory | Out-Null
$sourceInputs = @{}
$sourceHashes = @{}
$utf8 = New-Object System.Text.UTF8Encoding($false)
function Get-BytesHash([byte[]]$bytes) {
    $hasher = [System.Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($hasher.ComputeHash($bytes))).Replace('-','').ToLowerInvariant() }
    finally { $hasher.Dispose() }
}
foreach ($sourceName in @('01_validation.sql','02_analysis.sql','03_followup_checks.sql','04_consolidation_audit.sql','05_reconciliation_export.sql')) {
    $bytes = [System.IO.File]::ReadAllBytes((Join-Path $projectRoot "sql/postgres/$sourceName"))
    $sourceInputs[$sourceName] = [System.Text.Encoding]::UTF8.GetString($bytes)
    $sourceHashes[$sourceName] = Get-BytesHash $bytes
}

# The fixed target is displayed before requesting the password. No clipboard access.
$form = New-Object System.Windows.Forms.Form
$form.Text = 'Smart Desk - PostgreSQL read-only review'
$form.Size = New-Object System.Drawing.Size(530,230)
$form.StartPosition = 'CenterScreen'
$form.TopMost = $true
$form.FormBorderStyle = 'FixedDialog'
$form.MaximizeBox = $false
$label = New-Object System.Windows.Forms.Label
$label.Text = "PostgreSQL password (requested once for this task)`r`nlocalhost:5432 / smart_desk / postgres`r`nRead-only transactions. Password is not saved."
$label.Location = New-Object System.Drawing.Point(20,15)
$label.Size = New-Object System.Drawing.Size(480,70)
$box = New-Object System.Windows.Forms.TextBox
$box.UseSystemPasswordChar = $true
$box.Location = New-Object System.Drawing.Point(20,95)
$box.Size = New-Object System.Drawing.Size(475,25)
$ok = New-Object System.Windows.Forms.Button
$ok.Text = 'Run review'
$ok.Location = New-Object System.Drawing.Point(280,140)
$ok.Size = New-Object System.Drawing.Size(105,30)
$ok.DialogResult = [System.Windows.Forms.DialogResult]::OK
$cancel = New-Object System.Windows.Forms.Button
$cancel.Text = 'Cancel'
$cancel.Location = New-Object System.Drawing.Point(395,140)
$cancel.Size = New-Object System.Drawing.Size(100,30)
$cancel.DialogResult = [System.Windows.Forms.DialogResult]::Cancel
$form.Controls.AddRange(@($label,$box,$ok,$cancel))
$form.AcceptButton = $ok
$form.CancelButton = $cancel
$form.Add_Shown({ $box.Focus() })
Write-Output 'Waiting for one masked password entry in the local dialog.'
if ($form.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) {
    $form.Dispose()
    throw 'Password entry cancelled. No database connection attempted.'
}
$taskPassword = $box.Text
$box.Clear()
$form.Dispose()
if ([string]::IsNullOrEmpty($taskPassword)) { throw 'Empty password. No retry or connection attempted.' }

function Invoke-ReadOnlyPsql([string]$sql, [string]$outputName, [bool]$machineOutput) {
    $startInfo = New-Object System.Diagnostics.ProcessStartInfo
    $startInfo.FileName = $psqlPath
    $startInfo.Arguments = '-X -w -h localhost -p 5432 -U postgres -d smart_desk -v ON_ERROR_STOP=1 -P pager=off'
    if ($machineOutput) { $startInfo.Arguments += ' -q -A -t' }
    $startInfo.UseShellExecute = $false
    $startInfo.CreateNoWindow = $true
    $startInfo.RedirectStandardInput = $true
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true
    $startInfo.StandardOutputEncoding = [System.Text.Encoding]::UTF8
    $startInfo.StandardErrorEncoding = [System.Text.Encoding]::UTF8
    $startInfo.StandardInputEncoding = $utf8
    $startInfo.EnvironmentVariables['PGPASSWORD'] = $taskPassword
    $startInfo.EnvironmentVariables['PGCLIENTENCODING'] = 'UTF8'
    $startInfo.EnvironmentVariables['PGCONNECT_TIMEOUT'] = '8'
    $startInfo.EnvironmentVariables['PGAPPNAME'] = 'smart_desk_readonly_review'
    $startInfo.EnvironmentVariables['PGOPTIONS'] = '-c default_transaction_read_only=on -c statement_timeout=30000 -c search_path=public,pg_catalog'
    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $startInfo
    $null = $process.Start()
    $startInfo.EnvironmentVariables.Remove('PGPASSWORD')
    $stdoutTask = $process.StandardOutput.ReadToEndAsync()
    $stderrTask = $process.StandardError.ReadToEndAsync()
    $process.StandardInput.Write($sql)
    $process.StandardInput.Close()
    $process.WaitForExit()
    $stdout = $stdoutTask.GetAwaiter().GetResult()
    $stderr = $stderrTask.GetAwaiter().GetResult()
    $exitCode = $process.ExitCode
    $process.Dispose()
    [System.IO.File]::WriteAllText((Join-Path $outputDirectory $outputName), $stdout, (New-Object System.Text.UTF8Encoding($false)))
    if ($stderr) { Write-Output $stderr }
    if ($exitCode -ne 0) { throw "PostgreSQL review failed (exit $exitCode). Stopped; password will not be requested again." }
    Write-Output "Saved successful read-only output: $outputName"
}

try {
    $prefix = "BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;`nSET LOCAL statement_timeout = '30s';`nSET LOCAL search_path = public, pg_catalog;`n"
    $context = "SELECT '$runId' AS run_id, 'execution_context' AS output_id, current_database(), current_user, current_setting('transaction_read_only'), version(), transaction_timestamp();`n"
    $sql = $prefix + $context
    foreach ($name in @('01_validation.sql','02_analysis.sql','03_followup_checks.sql','04_consolidation_audit.sql')) {
        $content = $sourceInputs[$name]
        # 04 is executed inside this shared read-only snapshot instead of opening its own.
        $content = $content -replace '(?m)^BEGIN TRANSACTION READ ONLY;\s*$', '' -replace '(?m)^ROLLBACK;\s*$', ''
        $sql += "`n\echo === $name ===`n" + $content + "`n"
    }
    $sql += "ROLLBACK;`n"
    [System.IO.File]::WriteAllText((Join-Path $outputDirectory 'executed_review.sql'),$sql,$utf8)
    Invoke-ReadOnlyPsql $sql 'review.txt' $false
    $machineSql = $sourceInputs['05_reconciliation_export.sql'].Replace('SELECT jsonb_build_object(',"SELECT jsonb_build_object('run_id', '$runId', ")
    [System.IO.File]::WriteAllText((Join-Path $outputDirectory 'executed_export.sql'),$machineSql,$utf8)
    Invoke-ReadOnlyPsql $machineSql 'reconciliation.json' $true
    $outputHashes = @{}
    foreach ($outputName in @('review.txt','reconciliation.json','executed_review.sql','executed_export.sql')) {
        $outputHashes[$outputName] = Get-BytesHash ([System.IO.File]::ReadAllBytes((Join-Path $outputDirectory $outputName)))
    }
    $manifest = @{schema_version=1;run_id=$runId;status='completed';started_at=$startedAt;completed_at=[DateTime]::UtcNow.ToString('o');
        database='smart_desk';host='localhost';read_only=$true;sql_sha256=$sourceHashes;output_sha256=$outputHashes}
    [System.IO.File]::WriteAllText((Join-Path $outputDirectory 'manifest.json'),($manifest | ConvertTo-Json -Depth 6),$utf8)
    [System.IO.File]::WriteAllText((Join-Path $baseOutput 'latest-run.json'),(@{run_id=$runId} | ConvertTo-Json),$utf8)
    Write-Output "Completed immutable evidence run: $runId"
} finally {
    $taskPassword = $null
}
