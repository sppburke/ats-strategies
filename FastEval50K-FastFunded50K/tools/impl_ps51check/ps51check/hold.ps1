$handle=[IO.File]::Open("$x.lock",'Open','ReadWrite','None')
try{
 $timer=[Diagnostics.Stopwatch]::StartNew()
 [IO.File]::Create($ready).Dispose()
 while(![IO.File]::Exists($release)){
  if($timer.Elapsed.TotalSeconds -gt 100){throw}
  Start-Sleep -Milliseconds 100
 }
}finally{$handle.Dispose()}
'RELEASED'
