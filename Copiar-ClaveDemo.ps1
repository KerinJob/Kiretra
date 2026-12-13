# Solo para la cuenta de demostración local.
$ErrorActionPreference = 'Stop'
$roots = @([Environment]::GetFolderPath('LocalApplicationData'), $env:LOCALAPPDATA)
$paths = @($roots | Where-Object { $_ } | Select-Object -Unique | ForEach-Object {
    Join-Path $_ 'Kiretra\demo.credential.xml'
})
$file = $paths | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
if (!$file) {
    throw "No se encontró la credencial local de demo. Rutas revisadas: $($paths -join ', '). Usa el perfil de Windows donde se preparó la cuenta."
}
try {
    $credential = Import-Clixml -LiteralPath $file
    if ($credential -isnot [pscredential] -or $credential.UserName -ne 'demo' -or !$credential.Password.Length) {
        throw 'Credencial inesperada.'
    }
} catch {
    throw "No se pudo leer la credencial de demo en $file. Comprueba que usas el mismo usuario y equipo de Windows."
}
Set-Clipboard -Value ($credential.GetNetworkCredential().Password)
Write-Host 'Contraseña de demo copiada. Pégala en Kiretra y vacía el portapapeles después de ingresar.'
