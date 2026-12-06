import logging
import unittest

from whee.valkey import ValkeyStore

logging.basicConfig(level=logging.DEBUG)
logg = logging.getLogger()

class TestValkey(unittest.TestCase):

    def setUp(self):
        self.store = ValkeyStore(124)

    def test_valkey_get_put(self):
        # remove the initial delete once we are creating temporary test dbs 
        try:
            self.store.delete(b'foo')
        except:
            pass
        r = self.store.have(b'foo')
        self.assertFalse(r)
        self.store.put(b'foo', b'bar')
        r = self.store.have(b'foo')
        self.assertTrue(r)
        r = self.store.get(b'foo')
        self.assertEqual(r, b'bar')
        r = self.store.get(b'foo'.hex())
        self.assertEqual(r, b'bar')
        with self.assertRaises(FileExistsError):
            self.store.put(b'foo', b'baz')
        self.store.put(b'foo', b'baz', exist_ok=True)
        self.store.delete(b'foo')
        with self.assertRaises(FileNotFoundError):
            self.store.delete(b'foo')


    def test_valkey_fs_match(self):
        self.store.put(b'afoo', b'inky')
        self.store.put(b'abar', b'pinky')
        self.store.put(b'abaz', b'blinky')
        self.store.put(b'barbarbar', b'blinky')
        self.store.match(b'a')
        r = list(self.store)
        self.assertEqual(len(r), 3)

        self.store.match(b'ab')
        r = list(self.store)
        self.assertEqual(len(r), 2)

        self.store.delete(b'afoo')
        self.store.delete(b'abar')
        self.store.delete(b'abaz')
        self.store.delete(b'barbarbar')


    def test_valkey_start_stop(self):
        self.store.start()
        self.store.put(b'afoo', b'inky')
        self.store.put(b'abar', b'pinky')
        self.store.put(b'abaz', b'blinky')
        self.store.stop()
        r = self.store.get(b'afoo')
        self.assertEqual(r, b'inky')


    def test_valkey_close(self):
        self.store.put(b'foo', b'bar')
        self.store.close()


if __name__ == '__main__':
    unittest.main()
