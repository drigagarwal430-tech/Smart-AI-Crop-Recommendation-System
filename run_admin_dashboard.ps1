$ErrorActionPreference = "Stop"

$mysqlSecure = Read-Host "Enter the MySQL root password" -AsSecureString
$mysqlPtr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($mysqlSecure)
$adminSecure = Read-Host "Choose an admin dashboard password" -AsSecureString
$adminPtr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($adminSecure)

try {
    $env:MYSQL_PASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($mysqlPtr)
    $env:ADMIN_PASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($adminPtr)
    $port = 8508
    while (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
        $port++
    }
    Write-Host "Starting the admin dashboard. Keep this PowerShell window open."
    Write-Host "When Streamlit starts, open http://localhost:$port in your browser."
    & ".\venv\Scripts\python.exe" -m streamlit run admin_dashboard.py --server.port $port
}
finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($mysqlPtr)
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($adminPtr)
    $env:MYSQL_PASSWORD = $null
    $env:ADMIN_PASSWORD = $null
}
