$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
foreach ($lang in 'Malayalam','Marathi','Tamil'){
    $url="https://kaikki.org/dictionary/$lang/kaikki.org-dictionary-$lang.jsonl"
    $dest="work/$lang.jsonl"
    if(Test-Path $dest){continue}
    try {
        $r=Invoke-WebRequest $url -OutFile "$dest.partial" -PassThru -TimeoutSec 600
        if ($r.StatusCode -eq 200) {
            Move-Item -LiteralPath "$dest.partial" -Destination $dest
            Add-Content work/lexicon-log.txt "$(Get-Date -Format o) $url $($r.Headers['Last-Modified']) $((Get-FileHash $dest).Hash)"
        }
    }catch{Add-Content work/lexicon-log.txt "$(Get-Date -Format o) $url $($_.Exception.Message)"}
}
