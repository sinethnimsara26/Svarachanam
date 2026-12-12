param([string]$List='work/titles.txt')
$ErrorActionPreference='Stop'
$folder=New-Item -ItemType Directory -Force work/info
$titles=@(Get-Content -Encoding utf8 $List | Sort-Object -Unique)
for ($i=0;$i -lt $titles.Count;$i+=20){
    $batch=$titles[$i..([math]::Min($i+19,$titles.Count-1))] -join '|'
    $fingerprint=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($batch)))
    $path=Join-Path $folder "$fingerprint.json"
    if (Test-Path $path){continue}
    $url='https://commons.wikimedia.org/w/api.php?action=query&format=json&formatversion=2&redirects=1&prop=imageinfo&iiprop=url%7Csha1%7Cuser%7Ctimestamp%7Csize%7Cmime%7Cextmetadata&maxlag=5&titles='+[uri]::EscapeDataString($batch)
    $r=Invoke-WebRequest -Uri $url -UserAgent 'SvarachanamResearch/1.0 (phonetic corpus metadata audit)' -TimeoutSec 60
    $body=$r.Content | ConvertFrom-Json
    if (!$body.query){throw $r.Content}
    [IO.File]::WriteAllText($path,$r.Content)
    Add-Content work/info/log.txt "$(Get-Date -Format o) $fingerprint $url"
    Start-Sleep -Seconds 14
}
