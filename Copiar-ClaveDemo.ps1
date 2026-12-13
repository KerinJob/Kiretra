# Solo para la demostración local. No crea usuarios ni genera contraseñas.
$ErrorActionPreference = 'Stop'
$file = Join-Path $env:LOCALAPPDATA 'Kiretra\demo.credential.xml'
if (!(Test-Path -LiteralPath $file)) {
    throw 'No hay una cuenta de demostración preparada en este equipo. Consulta README.md para crear tu cuenta.'
}
$credential = Import-Clixml -LiteralPath $file
Set-Clipboard -Value $credential.GetNetworkCredential().Password
Write-Host 'Contraseña de demo copiada. Pégala en Kiretra y vacía el portapapeles después de ingresar.'
