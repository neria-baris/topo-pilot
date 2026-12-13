"""Run one dry HWBM stage in this process and report its peak committed memory (job 0282).

`python hwbm_dry_mem.py <out.json> <hwbm_jobs argv...>` runs `hwbm_jobs.main(argv)` and writes
{"rc", "cpu_s", "peak_commit_bytes", "peak_working_set_bytes"} to out.json. On Windows the peak
commit is PeakPagefileUsage of GetProcessMemoryInfo, the per-process peak that a job object
reports as PeakProcessMemoryUsed; elsewhere ru_maxrss stands in."""

from __future__ import annotations  # noqa: I001

import json
import sys
import time
from pathlib import Path

import hwbm_config as cfg  # noqa: F401  first: the sys.path convention

# isort: split
import hwbm_jobs as jobs


def peak_bytes() -> tuple:
    if sys.platform != "win32":
        import resource

        r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
        return r, r
    import ctypes
    from ctypes import wintypes

    class PMC(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                    ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                    ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                    ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.GetCurrentProcess.restype = wintypes.HANDLE
    k32.K32GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(PMC), wintypes.DWORD]
    pmc = PMC()
    pmc.cb = ctypes.sizeof(PMC)
    if not k32.K32GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb):
        raise OSError(ctypes.get_last_error(), "GetProcessMemoryInfo")
    return int(pmc.PeakPagefileUsage), int(pmc.PeakWorkingSetSize)


def main(argv: list) -> int:
    out, rest = Path(argv[0]), argv[1:]
    t0 = time.process_time()
    rc = jobs.main(rest)
    commit, ws = peak_bytes()
    out.write_bytes((json.dumps({"rc": rc, "cpu_s": time.process_time() - t0,
                                 "peak_commit_bytes": commit, "peak_working_set_bytes": ws,
                                 "argv": rest}, sort_keys=True) + "\n").encode())
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
