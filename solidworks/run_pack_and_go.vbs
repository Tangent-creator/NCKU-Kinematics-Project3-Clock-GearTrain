Option Explicit
Dim swApp, swModel, swExt, swPackAndGo, status, packDir, fso

packDir = "C:\Users\TGJ\AppData\Local\Temp\SW_PackAndGo_Out"
Set fso = CreateObject("Scripting.FileSystemObject")
If Not fso.FolderExists(packDir) Then fso.CreateFolder(packDir)

Set swApp = CreateObject("SldWorks.Application")
Set swModel = swApp.ActiveDoc
If swModel Is Nothing Then
    WScript.Echo "ERROR: No ActiveDoc"
    WScript.Quit 1
End If
WScript.Echo "ActiveDoc: " & swModel.GetTitle

Set swExt = swModel.Extension
Set swPackAndGo = swExt.GetPackAndGo(False)
swPackAndGo.IncludeDrawings = False
swPackAndGo.IncludeSimulationResults = True
swPackAndGo.IncludeToolboxComponents = True
swPackAndGo.FlattenToSingleFolder = True
swPackAndGo.SetSaveToName False, packDir
status = swExt.SavePackAndGo(swPackAndGo)
WScript.Echo "Native PackAndGo complete!"
