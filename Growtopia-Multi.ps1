<#
  Growtopia multi-instance launcher - automates the manual Process Explorer method:

    Instance 1: launch -> suspend -> close its mutex handles
    Instance 2: launch -> suspend -> close its mutex handles
    ...
    Last instance: launch (left running)
    Then resume all the suspended instances.

  Setup: put handle64.exe (Microsoft Sysinternals "Handle") in the same folder as this script.
  Run it via Launch-Growtopia-Instances.bat

  Tweaks:
    -Count        how many instances (default 3)
    -ResumeDelay  seconds to wait after the last instance is up, before resuming the others (default 2)
#>
param(
    [ValidateSet(2, 3, 4)][int]$Count = 3,
    [int]$ResumeDelay = 2,
    [string]$GameExe = "$env:LOCALAPPDATA\Growtopia\Growtopia.exe"
)

# Re-launch as administrator if needed
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "Requesting administrator rights..."
    Start-Process powershell.exe -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Count $Count -ResumeDelay $ResumeDelay -GameExe `"$GameExe`""
    exit
}

$handleExe = Join-Path $PSScriptRoot "handle64.exe"
if (-not (Test-Path $handleExe)) { Write-Host "handle64.exe not found next to this script." -ForegroundColor Red; pause; exit 1 }
if (-not (Test-Path $GameExe))   { Write-Host "Growtopia.exe not found at: $GameExe`nEdit the `$GameExe path at the top of this script." -ForegroundColor Red; pause; exit 1 }

Add-Type @"
using System;
using System.Runtime.InteropServices;
using System.Text;
public class Native {
  [DllImport("kernel32.dll", SetLastError=true)] public static extern IntPtr OpenProcess(uint access, bool inherit, int pid);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool CloseHandle(IntPtr h);
  [DllImport("ntdll.dll")] public static extern int NtSuspendProcess(IntPtr h);
  [DllImport("ntdll.dll")] public static extern int NtResumeProcess(IntPtr h);
  [DllImport("kernel32.dll", SetLastError=true)] public static extern bool OpenProcessToken(IntPtr process, uint access, out IntPtr token);
  [DllImport("advapi32.dll", SetLastError=true)] public static extern bool GetTokenInformation(IntPtr token, int infoClass, out uint info, int infoLength, out uint returned);
  [DllImport("advapi32.dll", SetLastError=true)] public static extern bool DuplicateTokenEx(IntPtr existingToken, uint access, IntPtr attributes, int impersonationLevel, int tokenType, out IntPtr newToken);
  [DllImport("userenv.dll", SetLastError=true)] public static extern bool CreateEnvironmentBlock(out IntPtr environment, IntPtr token, bool inherit);
  [DllImport("userenv.dll", SetLastError=true)] public static extern bool DestroyEnvironmentBlock(IntPtr environment);
  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)]
  public struct STARTUPINFO {
    public int cb;
    public string lpReserved, lpDesktop, lpTitle;
    public uint dwX, dwY, dwXSize, dwYSize, dwXCountChars, dwYCountChars, dwFillAttribute, dwFlags;
    public ushort wShowWindow, cbReserved2;
    public IntPtr lpReserved2, hStdInput, hStdOutput, hStdError;
  }
  [StructLayout(LayoutKind.Sequential)]
  public struct PROCESS_INFORMATION {
    public IntPtr hProcess, hThread;
    public uint dwProcessId, dwThreadId;
  }
  [DllImport("advapi32.dll", CharSet=CharSet.Unicode, SetLastError=true)]
  public static extern bool CreateProcessWithTokenW(IntPtr token, uint logonFlags, string applicationName,
      StringBuilder commandLine, uint creationFlags, IntPtr environment, string currentDirectory,
      ref STARTUPINFO startupInfo, out PROCESS_INFORMATION processInformation);
  public static bool IsProcessElevated(int pid) {
    IntPtr process = OpenProcess(0x1000, false, pid);
    if (process == IntPtr.Zero) return false;
    IntPtr token = IntPtr.Zero;
    try {
      if (!OpenProcessToken(process, 0x0008, out token)) return false;
      uint elevated = 0, returned = 0;
      return GetTokenInformation(token, 20, out elevated, sizeof(uint), out returned) && elevated != 0;
    } finally {
      if (token != IntPtr.Zero) CloseHandle(token);
      CloseHandle(process);
    }
  }
  public static bool StartAsUserFromProcess(int sourcePid, string applicationName, string commandLine,
      string currentDirectory, out int newPid, out int errorCode) {
    newPid = 0; errorCode = 0;
    IntPtr process = OpenProcess(0x1000, false, sourcePid);
    if (process == IntPtr.Zero) { errorCode = Marshal.GetLastWin32Error(); return false; }
    IntPtr sourceToken = IntPtr.Zero, primaryToken = IntPtr.Zero, environment = IntPtr.Zero;
    try {
      if (!OpenProcessToken(process, 0x000B, out sourceToken)) { errorCode = Marshal.GetLastWin32Error(); return false; }
      uint elevated = 0, returned = 0;
      if (!GetTokenInformation(sourceToken, 20, out elevated, sizeof(uint), out returned)) {
        errorCode = Marshal.GetLastWin32Error(); return false;
      }
      if (elevated != 0) { errorCode = 5; return false; }
      if (!DuplicateTokenEx(sourceToken, 0x02000000, IntPtr.Zero, 2, 1, out primaryToken)) {
        errorCode = Marshal.GetLastWin32Error(); return false;
      }
      if (!CreateEnvironmentBlock(out environment, primaryToken, false)) {
        errorCode = Marshal.GetLastWin32Error(); return false;
      }
      STARTUPINFO startup = new STARTUPINFO();
      startup.cb = Marshal.SizeOf(typeof(STARTUPINFO));
      PROCESS_INFORMATION info;
      StringBuilder mutableCommandLine = new StringBuilder(commandLine);
      if (!CreateProcessWithTokenW(primaryToken, 1, applicationName, mutableCommandLine,
          0x00000400, environment, currentDirectory, ref startup, out info)) {
        errorCode = Marshal.GetLastWin32Error(); return false;
      }
      newPid = unchecked((int)info.dwProcessId);
      CloseHandle(info.hThread); CloseHandle(info.hProcess);
      return true;
    } finally {
      if (environment != IntPtr.Zero) DestroyEnvironmentBlock(environment);
      if (primaryToken != IntPtr.Zero) CloseHandle(primaryToken);
      if (sourceToken != IntPtr.Zero) CloseHandle(sourceToken);
      CloseHandle(process);
    }
  }
}
"@

# Same suspend/resume that Process Explorer uses
function Set-Suspended([int]$ProcId, [bool]$Suspend) {
    $h = [Native]::OpenProcess(0x0800, $false, $ProcId)   # PROCESS_SUSPEND_RESUME
    if ($h -eq [IntPtr]::Zero) { throw "Can't open PID $ProcId (already closed?)" }
    if ($Suspend) { [Native]::NtSuspendProcess($h) | Out-Null } else { [Native]::NtResumeProcess($h) | Out-Null }
    [Native]::CloseHandle($h) | Out-Null
}

# Hex handle IDs of the Growtopia mutex(es) in a process
function Get-MutexHandles([int]$ProcId) {
    $out = @()
    $lines = & $handleExe -accepteula -nobanner -a -p $ProcId 2>$null
    foreach ($line in $lines) {
        if ($line -match '^\s*([0-9A-Fa-f]+):\s+Mutant\s+.*\\Growtopia\s*$') { $out += $Matches[1] }
    }
    return $out
}

function Close-GrowtopiaMutex([int]$ProcId) {
    $handles = @(Get-MutexHandles $ProcId)
    foreach ($h in $handles) {
        & $handleExe -accepteula -nobanner -c $h -p $ProcId -y 2>$null | Out-Null
    }
    return $handles.Count
}

# Wait until the process has created its mutex (returns $false if it never shows up or the process died)
function Wait-Mutex([int]$ProcId, [int]$TimeoutSec = 30) {
    $sw = [Diagnostics.Stopwatch]::StartNew()
    while ($sw.Elapsed.TotalSeconds -lt $TimeoutSec) {
        if (-not (Get-Process -Id $ProcId -ErrorAction SilentlyContinue)) { return $false }
        if (@(Get-MutexHandles $ProcId).Count -gt 0) { return $true }
        Start-Sleep -Milliseconds 200
    }
    return $false
}

# Launch the game and return the PID of the new process
function Start-Game {
    # Keep process and handle management elevated, but launch the game with the
    # unelevated desktop shell token so the Music Suite can control its windows.
    $sessionId = (Get-Process -Id $PID).SessionId
    $desktopShell = Get-Process -Name explorer -ErrorAction SilentlyContinue |
        Where-Object { $_.SessionId -eq $sessionId } |
        Where-Object { -not [Native]::IsProcessElevated($_.Id) } |
        Select-Object -First 1
    if (-not $desktopShell) {
        Write-Host "Couldn't find an unelevated desktop shell in this session to launch Growtopia." -ForegroundColor Red
        return $null
    }

    $newPid = 0
    $errorCode = 0
    $commandLine = '"' + $GameExe + '"'
    $started = [Native]::StartAsUserFromProcess(
        $desktopShell.Id, $GameExe, $commandLine, (Split-Path $GameExe), [ref]$newPid, [ref]$errorCode
    )
    if (-not $started) {
        Write-Host "Couldn't launch Growtopia as the desktop user (Windows error $errorCode)." -ForegroundColor Red
        return $null
    }
    return $newPid
}

$suspended = New-Object System.Collections.ArrayList
try {
    for ($i = 1; $i -le $Count; $i++) {
        $isLast = ($i -eq $Count)
        Write-Host "Instance $i of ${Count}: launching..."
        $procId = Start-Game
        if (-not $procId) { Write-Host "  couldn't find the new process" -ForegroundColor Red; break }

        $seen = Wait-Mutex $procId
        if (-not $seen) { Write-Host "  (didn't see the Growtopia mutex in PID $procId)" -ForegroundColor Yellow }

        if (-not $isLast) {
            try {
                Set-Suspended $procId $true
                [void]$suspended.Add($procId)
                Write-Host "  PID $procId suspended"
                $n = Close-GrowtopiaMutex $procId
                Write-Host "  closed $n mutex handle(s)"
            } catch { Write-Host "  $_" -ForegroundColor Red }
        } else {
            Write-Host "  PID $procId left running"
        }
    }

    if ($suspended.Count -gt 0) {
        Start-Sleep -Seconds $ResumeDelay
        foreach ($p in @($suspended)) {
            try { Set-Suspended $p $false; Write-Host "Resumed PID $p" } catch { Write-Host "  $_" -ForegroundColor Red }
            [void]$suspended.Remove($p)
            Start-Sleep -Milliseconds 500
        }
    }
    Write-Host "Done." -ForegroundColor Green
}
finally {
    # If anything went wrong, never leave an instance frozen
    foreach ($p in @($suspended)) { try { Set-Suspended $p $false } catch {} }
}
Start-Sleep -Seconds 5

