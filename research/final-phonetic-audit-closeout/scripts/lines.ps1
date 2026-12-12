$ProgressPreference='SilentlyContinue'
$ErrorActionPreference='Stop'
$dir=New-Item -ItemType Directory -Force work/slr
foreach($number in 79,63,64,65) {
    try{
        $landing=Invoke-WebRequest "https://www.openslr.org/$number/" -TimeoutSec 30
        $links=$landing.Links.href | Where-Object {$_ -match '/line_index[a-z_]*\.tsv$'}
        foreach($link in $links){
            $url=[uri]::new([uri]"https://www.openslr.org/$number/",$link)
            if($url.Host -notin 'www.openslr.org','openslr.trmal.net','openslr.elda.org','openslr.magicdatatech.com'){continue}
            $dest=Join-Path $dir "$number-$([IO.Path]::GetFileName($url.AbsolutePath))"
            if(Test-Path $dest){continue}
            try{
                $r=Invoke-WebRequest $url.AbsoluteUri.Replace('http:','https:') -TimeoutSec 45 -OutFile "$dest.tmp" -PassThru
                if($r.StatusCode -eq 200 -and (Get-Content "$dest.tmp" -TotalCount 1).Contains([char]9)){
                    Move-Item -LiteralPath "$dest.tmp" -Destination $dest
                    Add-Content work/slr/log.txt "$url $((Get-FileHash $dest).Hash)"
                }
            }catch{Add-Content work/slr/log.txt "$url $($_.Exception.Message)"}
        }
    }catch{Add-Content work/slr/log.txt "$number $($_.Exception.Message)"}
}
