import logging

import valkey

from whee import Interface, ensure_bytes_key

logg = logging.getLogger('whee.valkey')


class ValkeyStore(Interface):
    """Implements whee.Interface for Valkey
    """

    dbno_default = 0

    def __init__(self, passphrase, user=None, host='localhost', port=6379, dbno=None):
        if dbno == None:
            dbno = self.dbno_default
        self.db = valkey.Valkey(host=host, port=port, db=dbno)
        if user != None:
            self.db.auth(user, passphrase)
        self.db.ping()
        self.it = None
        self.crsr = 0
        self.i = 0
        self.pfx = None
        self.pfxl = -1


    def have(self, k):
        k = ensure_bytes_key(k)
        return bool(self.db.get(k))


    def get(self, k):
        k = ensure_bytes_key(k)
        r = self.db.get(k)
        if r == None:
            raise FileNotFoundError()
        logg.debug('valkeystore get {} -> {} ({})'.format(k, r, type(r)))
        return r


    def put(self, k, v, exist_ok=False):
        k = ensure_bytes_key(k)
        if self.have(k):
            if not exist_ok:
                raise FileExistsError(k.hex())
            logg.debug('valkeystore put (replace) {} <- {}'.format(k, v))
        else:
            logg.debug('valkeystore put {} <- {}'.format(k, v))
        self.db.set(k, v)


    def delete(self, k):
        k = ensure_bytes_key(k)
        if not self.have(k):
            raise FileNotFoundError
        logg.debug('valkeystore delete {}'.format(k))
        self.db.delete(k)


    def match(self, k):
        k = ensure_bytes_key(k)
        self.pfx = k
        logg.debug('key {} {}'.format(self.pfx, k))
        self.pfxl = len(k)
        self.crsr, self.it = self.db.scan(cursor=self.crsr, match=k + b'*')
        self.i = 0


    def __iter__(self):
        if self.it == None:
            self.match(b'')
        return self


    # TODO: example shows use both cursor and key match for iteration?
    def __next__(self):
        if self.crsr > 0:
            raise StopIteration()
        try:
            v = self.it[self.i]
        except IndexError:
            self.i = -1
            self.it = None
            self.crsr = 0
            self.pfx = None
            self.pfxl = -1
            raise StopIteration()

        if self.pfxl > len(v):
            raise StopIteration()

        if v[:self.pfxl] != self.pfx:
            raise StopIteration()

        self.i += 1
        return v


    def iter(self):
        return self.__iter__()


    def start(self, write=True):
        pass


    def stop(self):
        pass


    def close(self):
        self.db.close()


    def flush(self):
        pass
