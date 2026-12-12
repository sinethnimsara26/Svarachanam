param([string]$List='work/selected.txt')
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$folder=New-Item -ItemType Directory -Force work/media
$selected=Get-Content $List -Encoding utf8
foreach ($file in Get-ChildItem work/info/*.json){
    $pages=(Get-Content -Raw -Encoding utf8 $file.FullName | ConvertFrom-Json).query.pages
    foreach ($page in $pages){
        if (!$page.imageinfo -or $page.title -cnotin $selected){continue}
        $item=$page.imageinfo[0]
        if ($item.extmetadata.LicenseShortName.value -notin 'CC0','CC BY-SA 4.0','CC BY-SA 3.0'){continue}
        if ($item.url -notmatch '^https://upload\.wikimedia\.org/wikipedia/commons/' -or $item.size -gt 2000000 -or $item.sha1 -notmatch '^[0-9a-f]{40}$'){continue}
        $dest=Join-Path $folder $item.sha1
        if ((Test-Path $dest) -and (Get-FileHash $dest -Algorithm SHA1).Hash -eq $item.sha1){continue}
        try {
            $r=Invoke-WebRequest $item.url -OutFile $dest -PassThru -UserAgent 'SvarachanamResearch/1.0 (phonetic recording audit)' -TimeoutSec 45
            if ((Get-FileHash $dest -Algorithm SHA1).Hash -ne $item.sha1){throw 'SHA1 mismatch'}
            Add-Content work/media/log.txt "$(Get-Date -Format o) $($r.StatusCode) $($r.Headers['Content-Type']) $($item.sha1) $($item.url)"
        } catch {
            Add-Content work/media/log.txt "$(Get-Date -Format o) $($item.url) HTTP $([int]$_.Exception.Response.StatusCode)"
            if ("$_" -match '429|too many requests'){return}
        }
        Start-Sleep -Seconds 42
    }
}
