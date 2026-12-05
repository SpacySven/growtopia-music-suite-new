Option Explicit

Dim fso, shell, baseFolder, scriptPath, runnerPath
Dim pathValue, pathParts, folder, candidate, launcherPath

Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")

baseFolder = fso.GetParentFolderName(WScript.ScriptFullName)
scriptPath = fso.BuildPath(baseFolder, "growtopia_music_suite.py")

If Not fso.FileExists(scriptPath) Then
    MsgBox "growtopia_music_suite.py was not found beside start.vbs.", vbExclamation, "Growtopia Music Suite"
    WScript.Quit 1
End If

runnerPath = ""
pathValue = shell.Environment("PROCESS")("PATH")
pathParts = Split(pathValue, ";")

For Each folder In pathParts
    folder = Trim(Replace(folder, """", ""))
    If Len(folder) > 0 Then
        candidate = fso.BuildPath(folder, "pythonw.exe")
        If fso.FileExists(candidate) Then
            runnerPath = candidate
            Exit For
        End If
    End If
Next

If Len(runnerPath) = 0 Then
    For Each folder In pathParts
        folder = Trim(Replace(folder, """", ""))
        If Len(folder) > 0 Then
            candidate = fso.BuildPath(folder, "pyw.exe")
            If fso.FileExists(candidate) Then
                runnerPath = candidate
                Exit For
            End If
        End If
    Next
End If

If Len(runnerPath) = 0 Then
    MsgBox "Python's pythonw.exe was not found. Run install.bat or check that Python is on PATH.", _
           vbExclamation, "Growtopia Music Suite"
    WScript.Quit 1
End If

shell.CurrentDirectory = baseFolder
shell.Run """" & runnerPath & """ """ & scriptPath & """", 0, False
