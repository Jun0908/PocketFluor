param(
    [string]$CodexCommand = "codex",
    [string]$OutputDirectory = "outputs/Focus_LLM_Demo"
)

$ErrorActionPreference = "Stop"
$serverScript = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot "../mcp/focus_demo.py"))
$uvExe = (Get-Command uv -CommandType Application -ErrorAction Stop).Source
if (-not (Get-Command $CodexCommand -ErrorAction SilentlyContinue)) {
    throw "Codex CLI is required. Set -CodexCommand to its executable path if it is not on PATH."
}
$output = [System.IO.Path]::GetFullPath($OutputDirectory)
New-Item -ItemType Directory -Path $output -Force | Out-Null
$run = Join-Path $output ("llm-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $run | Out-Null
$captures = Join-Path $run "captures"
$arguments = @("run", "--script", $serverScript, "--simulate", "--serve", "--initiator", "llm",
               "--output", $captures)
$commandValue = ConvertTo-Json -InputObject $uvExe -Compress
$argumentsValue = ConvertTo-Json -InputObject $arguments -Compress
$launch = @(
    "exec", "--ignore-user-config", "--skip-git-repo-check", "--ephemeral", "--sandbox", "read-only",
    "--cd", $run, "--json",
    "-c", "mcp_servers.pocketfluor.command=$commandValue",
    "-c", "mcp_servers.pocketfluor.args=$argumentsValue",
    "-c", 'mcp_servers.pocketfluor.enabled_tools=["get_status","autofocus"]',
    "-c", 'mcp_servers.pocketfluor.default_tools_approval_mode="approve"'
)
$prompt = "Check the PocketFluor simulation with get_status. If simulation is active and physical Z and fluorescence are both false, find the sharpest view using autofocus once. Report the selected step, return step, score, sample count and run ID. Use only these two MCP tools with empty arguments."
& $CodexCommand @launch $prompt | Set-Content -LiteralPath (Join-Path $run "codex-events.jsonl") -Encoding utf8
if ($LASTEXITCODE -ne 0) { throw "Codex CLI exited with code $LASTEXITCODE." }

$records = @(Get-ChildItem -LiteralPath $run -Recurse -Filter run.json -File)
if ($records.Count -ne 1) { throw "Expected one run.json. Inspect the Codex event log in $run." }
$events = Get-Content -LiteralPath (Join-Path $run "codex-events.jsonl") | ConvertFrom-Json
$calls = @($events | Where-Object {
    $_.type -eq 'item.completed' -and $_.item.type -eq 'mcp_tool_call'
} | ForEach-Object { $_.item })
if (($calls.tool -join ',') -ne 'get_status,autofocus' -or
    @($calls | Where-Object { $_.server -ne 'pocketfluor' -or $_.status -ne 'completed' }).Count) {
    throw "Expected get_status followed by autofocus. Inspect $run."
}
$reply = $calls[1].result.structuredContent
if (-not $reply) { $reply = $calls[1].result.content[0].text | ConvertFrom-Json }
$saved = Get-Content -LiteralPath $records[0].FullName -Raw | ConvertFrom-Json
if ($saved.run_id -ne $reply.run_id -or $saved.returned_to_position -ne $reply.returned_to_position) {
    throw "The run on disk differs from the MCP response."
}
Get-FileHash -LiteralPath $records[0].FullName -Algorithm SHA256
