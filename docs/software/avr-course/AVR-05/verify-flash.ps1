# Read-only comparison of three LOCAL binary files; no MCU access.
param(
    [Parameter(Mandatory=$true)][string]$Expected,
    [Parameter(Mandatory=$true)][string]$Actual,
    [Parameter(Mandatory=$true)][string]$Previous
)
$ErrorActionPreference = 'Stop'
$e = [IO.File]::ReadAllBytes((Resolve-Path -LiteralPath $Expected).Path)
$a = [IO.File]::ReadAllBytes((Resolve-Path -LiteralPath $Actual).Path)
$o = [IO.File]::ReadAllBytes((Resolve-Path -LiteralPath $Previous).Path)
if ($e.Length -ne 252 -or $a.Length -ne 384 -or $o.Length -lt 384) {
    throw 'Unexpected file lengths; this script is specific to AVR-05 baseline.'
}
$patched = [byte[]]$e.Clone()
[Array]::Copy($e, 0, $patched, 0x64, 4) # Move original RESET
$patched[0]=0x3F; $patched[1]=0xCF # Jump to Urboot
$patched[2]=0x75; $patched[3]=0x72 # Observed marker
$diffNew = @(for ($i=0; $i -lt 252; $i++) {
    if ($patched[$i] -ne $a[$i]) { $i }
})
$diffOld = @(for ($i=252; $i -lt 384; $i++) {
    if ($o[$i] -ne $a[$i]) { $i }
})
$sha=[Security.Cryptography.SHA256]::Create()
try {
    $h1=[BitConverter]::ToString($sha.ComputeHash($patched)).Replace('-','')
    $h2=[BitConverter]::ToString($sha.ComputeHash([byte[]]$a[0..251])).Replace('-','')
} finally { $sha.Dispose() }
"Reconstructed SHA256: $h1"
"Actual prefix SHA256: $h2"
"New prefix differences: $($diffNew.Count)"
"Old suffix differences: $($diffOld.Count)"
if ($diffNew.Count -or $diffOld.Count) { throw 'Comparison differs from reported baseline.' }
