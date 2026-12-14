import logging
import unittest

from whee.testhelper import NormalTest, testrun
from whee.valkey import ValkeyStore

logging.basicConfig(level=logging.DEBUG)
logg = logging.getLogger()


class TestValkey(NormalTest, unittest.TestCase):

    def setUp(self):
        super().setUp()
        self.store = ValkeyStore(124)


    def tearDown(self):
        self.store.db.flushdb()


if __name__ == '__main__':
    unittest.main()
