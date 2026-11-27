$py = 'D:\django_python39\Python3\python.exe'
$node = 'C:\Users\Administrator\AppData\Local\nvs\node\22.20.0\x64\node.exe'
$root = 'F:\XCX\xcx\bz-main-vue3'
$appid = 'wxd146efc2737edc0f'
$modules = @(
  'cases.test_01_app_launch',
  'cases.test_02_login_navigation',
  'cases.test_04_visitor_booking_form',
  'cases.test_05_companion_flow',
  'cases.test_06_tabbar_workbench'
)

function Warm-Session {
  $env:NODE_OPTIONS = ''
  Set-Location (Join-Path $root 'tests\miniprogram-automator')
  & $node 'probe.js' *> 'probe.log'
  $ok = Select-String -Path 'probe.log' -Pattern 'PROBE_OK' -Quiet
  Set-Location $root
  return $ok
}

function Run-Module($module, $log) {
  Set-Location $root
  & $py 'tests\miniprogram\run.py' --platform ide --connect-only --no-warmup --module $module --appid $appid *> $log
}

Get-Process minitest -ErrorAction SilentlyContinue | Stop-Process -Force

foreach ($m in $modules) {
  $name = ($m -split '\.')[-1]
  $log = Join-Path $root ('tests\miniprogram\mod-' + $name + '.log')
  Write-Output ('=== ' + $name + ' ===')

  $warm = Warm-Session
  Write-Output ('warm: ' + $warm)
  Run-Module $m $log

  $line = Select-String -Path $log -Pattern 'case num' | Select-Object -Last 1
  $text = ''
  if ($line) { $text = $line.Line.Trim() }
  Write-Output ($name + ' => ' + $text)

  if ($text -match 'error num:([1-9])' -or $text -match 'failed num:([1-9])') {
    Write-Output ('retry ' + $name)
    Warm-Session | Out-Null
    Run-Module $m $log
    $line = Select-String -Path $log -Pattern 'case num' | Select-Object -Last 1
    if ($line) { Write-Output ($name + ' retry => ' + $line.Line.Trim()) }
  }
}

Write-Output 'ALL_DONE'
