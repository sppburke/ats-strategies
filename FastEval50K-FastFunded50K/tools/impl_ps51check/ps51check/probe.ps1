$timer=[Diagnostics.Stopwatch]::StartNew()
while(![IO.File]::Exists($ready)){
 if($timer.Elapsed.TotalSeconds -gt 15){throw}
 Start-Sleep -Milliseconds 100
}
if(![IO.File]::Exists("$x.lock")){throw}
try{
 $check=[IO.File]::Open("$x.lock",'Open','ReadWrite','None')
 $check.Dispose()
}catch [IO.IOException]{'BUSY';return}
throw
