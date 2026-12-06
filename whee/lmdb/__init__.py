import logging
import os

import lmdb
from xdg_base_dirs import xdg_data_home

from whee import Interface, ensure_bytes_key


logg = logging.getLogger('whee.lmdb')


class LMDBStore(Interface):
    """Implements whee.Interface for LMDB backed store
    """

    def __init__(self, passphrase=None, base=xdg_data_home, dbname=None):
        self.base = os.path.join(base, dbname)
        os.makedirs(self.base, exist_ok=True)
        self.db = lmdb.open(self.base)
        logg.info('create lmdbstore {}'.format(self.base))
        self.tx = None
        self.writing = False
        self.crsr = None
        self.pfx = None


    def __del__(self):
        try:
            if self.tx != None:
                self.tx.abort()
            self.db.close()
        except AttributeError:
            pass


    def __open(self, write=False):
        if self.tx == None:
            self.tx = self.db.begin(write=write)
        elif write and not self.writing:
            self.tx.commit()
            self.tx = self.db.begin(write=True)
        self.writing = write
        return self.tx


    def have(self, k):
        self.__open()
        k = ensure_bytes_key(k)
        return self.tx.get(k) != None


    def get(self, k):
        self.__open()
        k = ensure_bytes_key(k)
        v = self.tx.get(k)
        if v == None:
            raise FileNotFoundError()
        return v


    def put(self, k, v, exist_ok=False):
        self.__open(write=True)
        k = ensure_bytes_key(k)
        if not exist_ok:
            if self.have(k):
                raise FileExistsError()
        return self.tx.put(k, v)


    def match(self, k):
        self.__open()
        k = ensure_bytes_key(k)
        self.crsr = self.tx.cursor()
        if not self.crsr.set_range(k):
            self.crsr.close()
            self.crsr = None
            return
        self.pfx = k
        logg.debug('start iter with pfx {}'.format(self.pfx))
   

    def __iter__(self):
        if self.pfx == None:
            self.match(b'')
        logg.debug('start iter with pfx {}'.format(self.pfx))
        return self


    def iter(self):
        self.crsr = None
        return self.__iter__()


    def __next__(self):
        if self.crsr == None:
            raise StopIteration()
        k = self.crsr.key()
        logg.debug('next {} {}'.format(k, self.pfx))
        if len(self.pfx) > 0 and not k.startswith(self.pfx):
            self.crsr.close()
            self.crsr = None
            self.pfx = None
            raise StopIteration()
        if not self.crsr.next():
            self.crsr.close()
            self.crsr = None
            self.pfx = None
        return k


    def delete(self, k):
        self.__open(write=True)
        k = ensure_bytes_key(k)
        if not self.have(k):
            raise FileNotFoundError()
        return self.tx.delete(k)


    def start(self, write=True):
        self.__open(write)


    def flush(self):
        if self.tx != None:
            self.tx.commit()
        self.tx = None
        self.writing = False


    def abort(self):
        if self.tx != None:
            self.tx.abort()
        self.tx = None
        self.writing = False


    def stop(self):
        self.flush()


    def close(self):
        self.abort()
        self.db.close()
