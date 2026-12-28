import struct
from pathlib import Path
import tempfile
import unittest
import zlib
import mods


def patch(source, result, commands):
    body = b'BPS1' + bytes([128 + len(source), 128 + len(result), 128]) + commands
    body += struct.pack('<II', zlib.crc32(source), zlib.crc32(result))
    return body + struct.pack('<I', zlib.crc32(body))


class Mods(unittest.TestCase):
    def test_bps_all_opcodes_and_overlap(self):
        src = b'ABCDE'
        dst = b'AB!DEDEDEDE'
        data = patch(src, dst, bytes([132, 129, 33, 134, 134, 151, 134]))
        self.assertEqual(mods.bps(src, data), dst)
        with self.assertRaises(ValueError):
            mods.bps(b'ABCDF', data)
        with self.assertRaises(ValueError):
            mods.bps(src, data[:-1] + bytes([data[-1] ^ 1]))
        with self.assertRaises(ValueError):
            mods.bps(src, patch(src, b'A', bytes([131, 128])))

    def test_ips_literals_repeat_expand_truncate(self):
        p = b'PATCH\0\0\1\0\2xy\0\0\5\0\0\0\3ZEOF'
        self.assertEqual(mods.ips(b'ABC', p), b'Axy\0\0ZZZ')
        self.assertEqual(mods.ips(b'ABC', p+b'\0\0\2'), b'Ax')
        with self.assertRaises(ValueError):
            mods.ips(b'ABC',p[:-4])

    def test_profile_order_and_base_integrity(self):
        with tempfile.TemporaryDirectory() as folder:
            base, a, b = [Path(folder)/p for p in ('base.gba','a.ips','b.ips')]
            base.write_bytes(bytes(256))
            for path, value in [(a,b'A'),(b,b'B')]:
                path.write_bytes(b'PATCH\0\0\1\0\1'+value+b'EOF')
            first, key = mods.prepare(base,[a,b],'one')
            self.assertEqual(first[1],66)
            self.assertNotEqual(key, mods.prepare(base,[b,a],'one')[1])
            self.assertNotEqual(key, mods.prepare(base,[a,b],'two')[1])
            self.assertEqual(base.read_bytes(), bytes(256))
            with self.assertRaises(ValueError):
                mods.prepare(base,[a],'one','bad')
