import unittest
from experiments import audit


class AuditTests(unittest.TestCase):
    def test_signature(self):
        key = audit.Ed25519PrivateKey.generate()
        sig = key.sign(b"sample")
        self.assertTrue(audit.valid(key.public_key(), sig, b"sample"))
        self.assertFalse(audit.valid(key.public_key(), sig, b"other"))
        self.assertFalse(audit.valid(key.public_key(), b"", b"sample"))

    def test_paired_trial(self):
        rows = {r['method']: r for r in audit.trial(42, True)}
        self.assertEqual(rows['full']['hits'], 5)
        self.assertEqual(rows['combined']['accepted'], 0)
        self.assertEqual(rows['adaptive']['delay'], rows['random']['delay'])
        for name in ('random', 'fixed', 'adaptive'):
            self.assertEqual(rows[name]['checks'], 15)
        for r in audit.trial(42, False):
            self.assertEqual((r['fp'], r['hits'], r['delay']), (0, 0, None))

    def test_summary(self):
        rows = [r for i in range(5) for r in audit.trial(i, True)]
        fixed = audit.summary(rows)[0]
        self.assertEqual((fixed['sessions'], fixed['hits'], fixed['accepted']), (1, 5, 20))
