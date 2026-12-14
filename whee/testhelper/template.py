import unittest


class NormalTest:

    def setUp(self):
        self.store = None


    def set_store(self, store):
        self.store = store


    def test_get_put(self):
        r = self.store.have(b'foo')
        self.assertFalse(r)
        self.store.put(b'foo', b'bar')
        self.store.flush()
        r = self.store.have(b'foo')
        self.assertTrue(r)
        r = self.store.get(b'foo')
        self.assertEqual(r, b'bar')
        r = self.store.get(b'foo'.hex())
        self.assertEqual(r, b'bar')
        with self.assertRaises(FileExistsError):
            self.store.put(b'foo', b'baz')
        self.store.put(b'foo', b'baz', exist_ok=True)
        self.store.flush()
        self.store.delete(b'foo')
        with self.assertRaises(FileNotFoundError):
            self.store.delete(b'foo')


    def test_short(self):
        self.store.put(b'f', b'oo')
        self.store.put(b'fo', b'o')
        self.store.put(b'foo', b'')


    def test_match(self):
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


    def test_all(self):
        self.store.put(b'afoo', b'inky')
        self.store.put(b'abar', b'pinky')
        self.store.put(b'abaz', b'blinky')
        self.store.put(b'barbarbar', b'blinky')
        r = list(self.store)
        self.assertEqual(len(r), 4)

        r = list(self.store.iter())
        self.assertEqual(len(r), 4)


    def test_start_stop(self):
        self.store.start()
        self.store.put(b'afoo', b'inky')
        self.store.put(b'abar', b'pinky')
        self.store.put(b'abaz', b'blinky')
        self.store.stop()
        r = self.store.get(b'afoo')
        self.assertEqual(r, b'inky')


    def test_close(self):
        self.store.put(b'foo', b'bar')
        self.store.close()


def testrun():
    unittest.main()
