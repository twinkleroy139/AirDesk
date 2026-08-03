Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
strPath = fso.GetAbsolutePathName(".")
WshShell.Run "powershell -ExecutionPolicy Bypass -Command ""cd '" & strPath & "\backend'; py -m uvicorn app:app --host 0.0.0.0 --port 5000""", 0, False