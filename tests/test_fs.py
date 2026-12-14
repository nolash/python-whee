import logging
import unittest
import tempfile
import uuid
import shutil

from whee.testhelper import NormalTest, testrun
from whee.fs import FsStore

logging.basicConfig(level=logging.DEBUG)
logg = logging.getLogger()


class TestFs(NormalTest, unittest.TestCase):

    def setUp(self):
        super().setUp()
        self.base = tempfile.mkdtemp()
        uu = uuid.uuid4()
        self.store = FsStore(base=self.base, dbname=str(uu), levels=2)


    def tearDown(self):
        shutil.rmtree(self.base)


if __name__ == '__main__':
    unittest.main()
