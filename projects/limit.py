"""Voluntary CPU ceiling for a render tree on Windows.

Only the queue runner puts itself and subsequently launched children in a new job.
No settings are changed on the desktop or on other applications. Failure leaves
the queue's original below-normal scheduling in effect.
"""
import ctypes
from ctypes import wintypes as w
import os
import psutil


class Ceiling:
    """A CPU cap, as a percentage of the machine's total scheduled CPU time."""
    def __init__(self):
        self.handle=None
        self.percent=None
        self.error=None
        if os.name!='nt':return
        k=ctypes.WinDLL('kernel32',use_last_error=True)
        k.CreateJobObjectW.argtypes=[w.LPVOID,w.LPCWSTR]
        k.CreateJobObjectW.restype=w.HANDLE
        k.SetInformationJobObject.argtypes=[w.HANDLE,ctypes.c_int,w.LPVOID,w.DWORD]
        k.SetInformationJobObject.restype=w.BOOL
        k.GetCurrentProcess.restype=w.HANDLE
        k.AssignProcessToJobObject.argtypes=[w.HANDLE,w.HANDLE]
        k.AssignProcessToJobObject.restype=w.BOOL
        k.CloseHandle.argtypes=[w.HANDLE]
        k.CloseHandle.restype=w.BOOL
        self.k=k
        self.handle=k.CreateJobObjectW(None,None)
        if not self.handle:
            self.error=ctypes.get_last_error()
            return
        busy=psutil.cpu_percent(.25)
        if not self.set(10 if busy>80 else 22) or not k.AssignProcessToJobObject(self.handle,k.GetCurrentProcess()):
            self.error=ctypes.get_last_error()
            k.CloseHandle(self.handle)
            self.handle=None
            self.percent=None
            return
        # The queue owns this job to the end of its process. Child processes inherit the cap.
        os.environ['CINETIC_JOB_CAPPED']='yes'

    def set(self,percent):
        if not self.handle:return False
        # JOBOBJECT_CPU_RATE_CONTROL_INFORMATION, ENABLE | HARD_CAP, hundredths of a percent.
        cfg=(w.DWORD*2)(0x1|0x4,round(percent*100))
        if not self.k.SetInformationJobObject(self.handle,15,ctypes.byref(cfg),ctypes.sizeof(cfg)):
            return False
        self.percent=percent
        return True

    def adapt(self,load):
        if self.handle:
            if load>=86 and self.percent>10:self.set(10)
            elif load<=60 and self.percent<22:self.set(22)


if __name__=='__main__':
    limit=Ceiling()
    print('Local CPU ceiling',limit.percent,'error',limit.error,flush=True)

