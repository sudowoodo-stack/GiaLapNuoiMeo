from ctypes import *
from ctypes.wintypes import *
from pathlib import Path
import os, subprocess, time, uuid
from PIL import Image, ImageStat

# Windows player needs a real swap chain. Never switch the user to this desktop.
class Startup(Structure):
    _fields_=[("cb",DWORD),("lpReserved",LPWSTR),("lpDesktop",LPWSTR),("lpTitle",LPWSTR),("attrs",DWORD*8),("wShowWindow",WORD),("cbReserved2",WORD),("lpReserved2",c_void_p),("hStdInput",HANDLE),("hStdOutput",HANDLE),("hStdError",HANDLE)]
class Process(Structure):
    _fields_=[("process",HANDLE),("thread",HANDLE),("pid",DWORD),("tid",DWORD)]
u=windll.user32
k=windll.kernel32
u.CreateDesktopW.restype=HANDLE
name="MucHud"+uuid.uuid4().hex
handle=u.CreateDesktopW(name,None,None,0,0x1FF,None)
if not handle:raise WinError()
try:
    os.environ.update(ALLUSERSPROFILE=os.environ["ProgramData"], PUBLIC="C:\\Users\\Public",HOME=os.environ["USERPROFILE"])
    root=Path(__file__).resolve().parents[2]
    os.chdir(root)
    started=time.time_ns()
    log=root/"Art/QA/Hud/Player.log"
    log.parent.mkdir(exist_ok=True,parents=True)
    cmd=subprocess.list2cmdline([str(root/"Build/Muc.exe"),"-checkHome","-hudTest","-force-d3d11","-screen-fullscreen","0","-screen-width","1600","-screen-height","900","-logFile",str(log)])
    si=Startup(cb=sizeof(Startup),lpDesktop=name)
    p=Process()
    if not k.CreateProcessW(None,create_unicode_buffer(cmd),None,None,False,0,None,None,byref(si),byref(p)):raise WinError()
    k.CloseHandle(HANDLE(p.thread))
    proc=HANDLE(p.process)
    try:
        if k.WaitForSingleObject(proc,75000)!=0:
            k.TerminateProcess(proc,1)
            raise TimeoutError()
        code=DWORD()
        if not k.GetExitCodeProcess(proc,byref(code)) or code.value:raise RuntimeError(code.value)
    finally:k.CloseHandle(proc)
finally:u.CloseDesktop(HANDLE(handle))
lines=log.read_text(encoding="utf8",errors="replace")
assert log.stat().st_mtime_ns>=started
for failure in ("Exception:", "GUI Error", "Rendering stopped", "Shader error", "Assertion failed", "Assert failed"):
    assert failure not in lines, failure
assert "MUC hunt caught=3 bond=6" in lines
for view in ("Menu","Care","Zoom","Bag","Journal","Timing","Hunt","Shop"):
    path=log.with_name(view+".png")
    assert f"MUC HUD {view} 1600x900" in lines and path.stat().st_mtime_ns>=started,view
    with Image.open(path) as image:
        assert image.size==(1600,900) and min(ImageStat.Stat(image.convert("RGB")).stddev)>12,view
    print(view,"OK")
