import logging
import unittest

from whee.mem import MemStore

logging.basicConfig(level=logging.DEBUG)
logg = logging.getLogger()


class TestMem(unittest.TestCase):

    def setUp(self):
        self.store = MemStore()


    def test_get_put(self):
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
        
    def test_mem_start_stop(self):
        self.store.start()
        self.store.put(b'afoo', b'inky')
        self.store.put(b'abar', b'pinky')
        self.store.put(b'abaz', b'blinky')
        self.store.stop()
        r = self.store.get(b'afoo')
        self.assertEqual(r, b'inky')


    def test_mem_close(self):
        self.store.put(b'foo', b'bar')
        self.store.close()


if __name__ == '__main__':
    unittest.main()
