import logging

from whee import Interface, ensure_hex_key

logg = logging.getLogger('memstore')


class MemStore(Interface):
    """Memstore implements the whee.Interface for python dicts in in-process memory.
    """

    def __init__(self):
        self.v = {}
        self.__to_store_key = ensure_hex_key
        self.it = None
        self.pfx = None
        self.pfxl = -1
        self.idx = -1


    def all(self):
        self.it = list(self.v.keys())
        self.it.sort()
        if len(self.it) > 0:
            self.idx = 0
            self.pfx = b''
            self.pfxl = 0
        return self.it


    def match(self, k):
        k = self.__to_store_key(k)
        l = len(k)
        self.all()
        self.pfx = k
        self.pfxl = len(k)
        logg.debug('match {}'.format(k))
        if len(k) == 0:
            if self.idx > -1:
                return self.it[0]
        c = 0
        r = None
        for v in self.it:
            if v[:l] == k:
                r = v
                break
            self.idx += 1

        return r


    def have(self, k):
        k = self.__to_store_key(k)
        return bool(self.v.get(k))


    def __next__(self):
        if self.idx < 0:
            raise StopIteration()
        v = None
        try:
            v = self.it[self.idx]
            self.idx += 1
        except IndexError:
            self.it = None
            self.idx = -1
            raise StopIteration()

        if self.pfxl > len(v):
            raise StopIteration()

        if v[:self.pfxl] != self.pfx:
            raise StopIteration()

        return v


    def __iter__(self):
        if self.it == None:
            self.match(b'')
        logg.debug('start iter with pfx {}'.format(self.it))
        return self


    def iter(self):
        return self.__iter__()


    def get(self, k):
        k = self.__to_store_key(k)
        r = self.v.get(k)
        if r == None:
            raise FileNotFoundError(k)
        logg.debug('memstore get {} -> {}'.format(k, r))
        return r


    def put(self, k, v, exist_ok=False):
        k = self.__to_store_key(k)
        if self.have(k):
            if not exist_ok:
                raise FileExistsError()
            logg.debug('memstore put (replace) {} <- {}'.format(k, v))
        else:
            logg.debug('memstore put {} <- {}'.format(k, v))
        self.v[k] = v


    def delete(self, k):
        k = self.__to_store_key(k)
        if not self.have(k):
            raise FileNotFoundError
        logg.debug('memstore delete {}'.format(k))
        del self.v[k]


    def start(self, write=False):
        #raise PermissionError()
        pass


    def stop(self):
        #raise PermissionError()
        pass


    def close(self):
        pass


    def flush(self):
        pass
