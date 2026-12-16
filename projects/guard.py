"""Low-priority, bounded desktop rendering. Monitor the machine and suspend a job under memory pressure."""
import ctypes, sys, os, shutil, time
from pathlib import Path
import psutil

GIB=1024**3


def gentle():
    if os.name=='nt' and os.environ.get('CINETIC_JOB_CAPPED')!='yes':
        psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    for var in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:
        os.environ[var]='2'


def commit_room():
    """Additional memory that can be committed on Windows, in GiB.

    Pressure here can fail a process even when its working set fits in RAM.
    Read only. No process or system settings are changed.
    """
    if sys.platform != 'win32':
        return None
    class Status(ctypes.Structure):
        _fields_ = [('size', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [
            (field, ctypes.c_ulonglong) for field in
            ('physical', 'ram', 'limit', 'commit', 'virtual', 'address', 'other')]
    stat = Status()
    stat.size = ctypes.sizeof(Status)
    try:
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
            return stat.commit / GIB
    except (OSError, ValueError, AttributeError):
        pass
    return None


def budget(folder,minimum=8):
    disk=shutil.disk_usage(folder).free/GIB
    if disk<3:raise OSError(f'Free disk is {disk:.2f} GiB. Stopping before the volume fills.')
    for attempt in range(61):
        free = psutil.virtual_memory().available/GIB
        extra = commit_room()
        if free>=minimum+int(attempt>0) and (extra is None or extra>=max(4.,minimum*.6)):
            return free
        if not attempt:
            note = f', {extra:.2f} GiB commit headroom' if extra is not None else ''
            print(f'Only {free:.2f} GiB RAM available{note}. Letting other apps take priority.',flush=True)
        if attempt != 60:
            time.sleep(3)
    raise MemoryError('Insufficient memory headroom to continue this render.')


def gpu_memory():
    # Windows exposes the dedicated and shared commitment for each physical adapter via PDH.
    if sys.platform!='win32':return ()
    try:
        from ctypes import wintypes as w
        class Val(ctypes.Structure):
            _fields_=[('status',w.DWORD),('value',ctypes.c_longlong)]
        class Entry(ctypes.Structure):
            _fields_=[('name',w.LPWSTR),('val',Val)]
        dll=ctypes.WinDLL('pdh')
        q=ctypes.c_void_p()
        if dll.PdhOpenQueryW(None,0,ctypes.byref(q))!=0:return ()
        try:
            counters=[]
            for name in ['Dedicated Usage','Shared Usage']:
                ctr=ctypes.c_void_p()
                result=dll.PdhAddEnglishCounterW(q,fr'\GPU Adapter Memory(*)\{name}',0,ctypes.byref(ctr))
                if result:return ()
                counters.append(ctr)
            if dll.PdhCollectQueryData(q)!=0:return ()
            readings=[]
            for ctr in counters:
                n=w.DWORD();size=w.DWORD()
                dll.PdhGetFormattedCounterArrayW(ctr,0x400,ctypes.byref(size),ctypes.byref(n),None)
                if size.value==0:return ()
                buf=ctypes.create_string_buffer(size.value)
                if dll.PdhGetFormattedCounterArrayW(ctr,0x400,ctypes.byref(size),ctypes.byref(n),buf)!=0:return ()
                values=ctypes.cast(buf,ctypes.POINTER(Entry))
                readings.append(sum(values[i].val.value for i in range(n.value) if values[i].val.status in (0,1) and '_total' not in values[i].name.lower())/GIB)
            return tuple(readings)
        finally:dll.PdhCloseQuery(q)
    except (OSError,ValueError,TypeError):
        return ()


def report(folder):
    free=budget(folder)
    g=gpu_memory()
    ram=sum(p.memory_info().rss for p in [psutil.Process(),*psutil.Process().children(recursive=True)] if p.is_running())/GIB
    extra = commit_room()
    room = f' | commit room {extra:.2f}GiB' if extra is not None else ''
    return f'job {ram:.2f}GiB | available {free:.2f}GiB'+room+(f' | GPU system-wide dedicated {g[0]:.2f} shared {g[1]:.2f} GiB' if g else '')


if __name__=='__main__':print(report('.'))
