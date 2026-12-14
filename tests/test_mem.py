import logging
import unittest

from whee.testhelper import NormalTest, testrun
from whee.mem import MemStore

logging.basicConfig(level=logging.DEBUG)
logg = logging.getLogger()


class TestMem(NormalTest, unittest.TestCase):

    def setUp(self):
        super().setUp()
        self.store = MemStore()


if __name__ == '__main__':
    unittest.main()
