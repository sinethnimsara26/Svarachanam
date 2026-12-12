$ErrorActionPreference='Stop'
$cache=New-Item -Force -ItemType Directory work/commons
foreach ($code in 'mal','tam','kan','mar'){
  $next=''
  for ($i=0;$i -lt 600;$i++){
    $path=Join-Path $cache "$code-$i.json"
    $url="https://commons.wikimedia.org/w/api.php?action=query&format=json&list=categorymembers&cmtitle=Category%3ALingua_Libre_pronunciation-$code&cmlimit=500&cmtype=file&maxlag=5$next"
    if (!(Test-Path $path)){
      Start-Sleep -Seconds 10
      try {
        $r=Invoke-WebRequest -Uri $url -UserAgent 'SvarachanamResearch/1.0 (phonetic corpus metadata audit)' -TimeoutSec 35
        $data=$r.Content | ConvertFrom-Json
        if (!$data.query){throw $r.Content}
        [IO.File]::WriteAllText($path,$r.Content)
        Add-Content work/commons/log.txt "$(Get-Date -Format o) $url $($data.query.categorymembers.Count)"
      } catch {
        Add-Content work/commons/log.txt "$(Get-Date -Format o) $url $_"
        if ("$_" -match 'too many requests|429'){Start-Sleep -Seconds 120; return}
        break
      }
    } else {$data=Get-Content -Raw $path | ConvertFrom-Json}
    if (!$data.continue){break}
    $next='&continue='+[uri]::EscapeDataString($data.continue.continue)+'&cmcontinue='+[uri]::EscapeDataString($data.continue.cmcontinue)
  }
}
