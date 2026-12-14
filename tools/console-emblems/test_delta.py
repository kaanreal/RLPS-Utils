import json
import struct
import unittest

from build_delta import DELTA, SPEC, encode_delta, patch_bytes


class DeltaTests(unittest.TestCase):
    def setUp(self):
        self.groups = json.loads(SPEC.read_text(encoding="utf-8"))["patches"]

    def test_exact_rebuild(self):
        self.assertEqual(encode_delta(patch_bytes(self.groups)), DELTA.read_bytes())

    def test_preserve_upstream(self):
        original = patch_bytes({"original": self.groups["original_rlps_utils"]})
        self.assertEqual(original, {0x106128: 0xff, 0x106129: 0xff, 0x4ca604: 0})
        combined = patch_bytes(self.groups)
        self.assertTrue(all(combined[k] == v for k, v in original.items()))

    def test_overlapping_changes_rejected(self):
        with self.assertRaises(ValueError):
            patch_bytes({"a": [{"offset": "0x100", "data": "ff"}],
                         "b": [{"offset": "0x100", "data": "ff"}]})

    def test_delta_layout(self):
        data = DELTA.read_bytes()
        self.assertEqual(data[:6], b"DELTA\0")
        cursor, previous_end = 14, 0
        count = struct.unpack_from("<q", data, 6)[0]
        for _ in range(count):
            offset, length = struct.unpack_from("<qq", data, cursor)
            self.assertGreater(length, 0)
            self.assertGreaterEqual(offset, previous_end)
            cursor += 16 + length
            previous_end = offset + length
        self.assertEqual(cursor, len(data))


if __name__ == "__main__":
    unittest.main()
