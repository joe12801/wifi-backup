import ctypes
from ctypes import wintypes

advapi32 = ctypes.windll.advapi32


class CREDENTIALW(ctypes.Structure):
    _fields_ = [
        ('Flags', wintypes.DWORD),
        ('Type', wintypes.DWORD),
        ('TargetName', wintypes.LPWSTR),
        ('Comment', wintypes.LPWSTR),
        ('LastWritten', wintypes.FILETIME),
        ('CredentialBlobSize', wintypes.DWORD),
        ('CredentialBlob', ctypes.POINTER(ctypes.c_byte)),
        ('Persist', wintypes.DWORD),
        ('AttributeCount', wintypes.DWORD),
        ('Attributes', ctypes.c_void_p),
        ('TargetAlias', wintypes.LPWSTR),
        ('UserName', wintypes.LPWSTR),
    ]


def get_token():
    cred = ctypes.POINTER(CREDENTIALW)()
    ok = advapi32.CredReadW('git:https://github.com', 1, 0, ctypes.byref(cred))
    if not ok:
        return None
    try:
        cb = cred.contents.CredentialBlob
        n = cred.contents.CredentialBlobSize
        raw = bytes(cb[i] for i in range(n))
        return raw.decode('utf-16le')
    finally:
        advapi32.CredFree(cred)


if __name__ == '__main__':
    t = get_token()
    print('token ok len', len(t or ''))
    print('prefix', (t or '')[:4], 'user?', (t or '')[:8])
