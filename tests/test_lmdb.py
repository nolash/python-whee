import logging
import unittest
import tempfile
import uuid
import shutil

from whee.testhelper import NormalTest, testrun
from whee.lmdb import LMDBStore

logging.basicConfig(level=logging.DEBUG)
logg = logging.getLogger()


class TestLMDB(NormalTest, unittest.TestCase):

    def setUp(self):
        super().setUp()
        self.base = tempfile.mkdtemp()
        uu = uuid.uuid4()
        store = LMDBStore(base=self.base, dbname=str(uu))
        store = store
        self.set_store(store)


    def tearDown(self):
        shutil.rmtree(self.base)


if __name__ == '__main__':
    unittest.main()
