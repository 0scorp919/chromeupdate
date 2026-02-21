$GIT = "C:\!Oleksii_Rovnianskyi\apps\git\cmd\git.exe"
$GH  = "C:\!Oleksii_Rovnianskyi\apps\bin\gh.exe"
$DIR = "C:\!Oleksii_Rovnianskyi\devops\chromeupdate"

Set-Location -LiteralPath $DIR
Write-Host "PWD: $((Get-Location).Path)"

& $GIT init
& $GIT config user.email "security@capsule.local"
& $GIT config user.name "0scorp919"
& $GIT add .
& $GIT status --short
& $GIT commit -m "feat: v9.4.15 - CAPSULE_ROOT auto-detect, portable launchers, GitHub-ready"
& $GIT log --oneline -3

# Read token
$envFile = "C:\!Oleksii_Rovnianskyi\devops\gitupdate\.env"
$token = (Get-Content $envFile | Where-Object { $_ -match "GH_TOKEN_SECURITY" } | ForEach-Object { $_.Split("=",2)[1].Trim() })
Write-Host "Token length: $($token.Length)"

$env:GH_TOKEN = $token
& $GH repo create 0scorp919/chromeupdate --public --source=. --remote=origin --description "Chrome portable auto-update manager for Autonomous Capsule"

$env:GIT_SSH_COMMAND = "ssh -i C:/!Oleksii_Rovnianskyi/apps/git/.ssh/id_ed25519_security -o StrictHostKeyChecking=no -F C:/!Oleksii_Rovnianskyi/apps/git/.ssh/config"
& $GIT push -u origin main

Write-Host "DONE"
