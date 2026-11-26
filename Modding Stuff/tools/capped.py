"""Run a command with a hard RAM ceiling so it can never freeze the PC (user 2026-11-13: "u froze my pc u need to limit how
much ram pyton uses"). A Windows job object holds this launcher and everything it starts (multiprocessing workers too):
together they may commit at most --mb MB; past that their allocations fail (MemoryError, the run stops) instead of the
whole machine paging. Below-normal priority keeps the desktop responsive.

python -X utf8 tools/capped.py [--mb 6144] -- python -E -X utf8 script.py args...
"""
import ctypes
import subprocess
import sys
from ctypes import wintypes

DEFAULT_MB = 6144           # of 32 GB: leaves the game, the browser and a parallel run room

JOB_OBJECT_LIMIT_PRIORITY_CLASS = 0x20
JOB_OBJECT_LIMIT_JOB_MEMORY = 0x200
JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x2000
BELOW_NORMAL_PRIORITY_CLASS = 0x4000
JobObjectExtendedLimitInformation = 9


class IO_COUNTERS(ctypes.Structure):
    _fields_ = [(n, ctypes.c_ulonglong) for n in ("ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
                                                    "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]


class BASIC_LIMIT(ctypes.Structure):
    _fields_ = [("PerProcessUserTimeLimit", ctypes.c_longlong), ("PerJobUserTimeLimit", ctypes.c_longlong),
                ("LimitFlags", wintypes.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", wintypes.DWORD),
                ("Affinity", ctypes.c_size_t), ("PriorityClass", wintypes.DWORD), ("SchedulingClass", wintypes.DWORD)]


class EXTENDED_LIMIT(ctypes.Structure):
    _fields_ = [("BasicLimitInformation", BASIC_LIMIT), ("IoInfo", IO_COUNTERS),
                ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]


def cap_this_process(mb):
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateJobObjectW.restype = wintypes.HANDLE
    k32.GetCurrentProcess.restype = wintypes.HANDLE
    job = k32.CreateJobObjectW(None, None)
    if not job:
        raise OSError(ctypes.get_last_error(), "CreateJobObject")
    info = EXTENDED_LIMIT()
    info.BasicLimitInformation.LimitFlags = (JOB_OBJECT_LIMIT_JOB_MEMORY | JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE |
                                             JOB_OBJECT_LIMIT_PRIORITY_CLASS)
    info.BasicLimitInformation.PriorityClass = BELOW_NORMAL_PRIORITY_CLASS
    info.JobMemoryLimit = mb * 1024 * 1024
    if not k32.SetInformationJobObject(wintypes.HANDLE(job), JobObjectExtendedLimitInformation, ctypes.byref(info),
                                       ctypes.sizeof(info)):
        raise OSError(ctypes.get_last_error(), "SetInformationJobObject")
    if not k32.AssignProcessToJobObject(wintypes.HANDLE(job), wintypes.HANDLE(k32.GetCurrentProcess())):
        raise OSError(ctypes.get_last_error(), "AssignProcessToJobObject")
    return job      # kept open: closing it (this launcher exiting) kills anything left over


def main():
    args = sys.argv[1:]
    mb = DEFAULT_MB
    if args[:1] == ["--mb"]:
        mb, args = int(args[1]), args[2:]
    if args[:1] == ["--"]:
        args = args[1:]
    if not args:
        sys.exit(__doc__)
    job = cap_this_process(mb)  # noqa: F841 (the handle must stay open while the command runs)
    r = subprocess.run(args)
    if r.returncode:
        print(f"[capped] exit {r.returncode} (RAM cap {mb} MB: a MemoryError above means the cap stopped it)", file=sys.stderr)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
