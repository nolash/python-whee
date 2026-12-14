import os
import logging

from xdg_base_dirs import xdg_data_home

from whee import Interface

logg = logging.getLogger('whee.fs')


class FsStore(Interface):
    """Implements whee.Interface for Fs backed store
    """

    def __init__(self, passphrase=None, base=xdg_data_home, dbname=None, levels=2):
        self.base = os.path.join(base, dbname)
        os.makedirs(self.base, exist_ok=True)
        self.levels = levels
        logg.info('create fsstore {}'.format(self.base))
        self.k = None
        self.i = -1
        self.l = 0


    def have(self, k):
        fp = self.to_levelpath(k)
        return os.path.isfile(fp)


    def get(self, k):
        fp = self.to_levelpath(k)
        f = open(fp, 'rb')
        v = f.read()
        f.close()
        logg.debug('fsstore get {} -> {}'.format(k, v))
        return v


    def put(self, k, v, exist_ok=False):
        fp = self.to_levelpath(k)
        if not exist_ok:
            if os.path.exists(fp):
                raise FileExistsError(k.hex())
        dp = os.path.dirname(fp)
        os.makedirs(dp, exist_ok=True)
        f = open(fp, 'wb')
        f.write(v)
        f.close()
        logg.debug('fs put {} under {}'.format(k, fp))


    def match(self, k):
        if self.l == 0:
            self.k = []
            self.i = 0
        if isinstance(k, bytes):
            k = k.hex()

        if self.l == 0:
            v = self.to_levelsub(k)
            if v[0] == '_':
                dp = os.path.join(self.base, '_')
                d = []
                try:
                    d = os.listdir(dp)
                except FileNotFoundError:
                    pass
                for v in d:
                    if v[0] == '.':
                        continue
                    if len(v) < len(k):
                        continue
                    if v[len(k)] == k:
                        self.k.append(k)

        self.l += 1
        dp = self.to_levelpath(k, trunc_short=False)
        d = os.listdir(dp)
        for v in d:
            if v[0] == '.':
                continue
            if v[0] == '_':
                continue
            fp = os.path.join(dp, v)
            part = k + v
            if os.path.isdir(fp):
                self.match(part)
                continue
            self.k.append(part)


    def __iter__(self):
        if self.k != None:
            return self
        self.match(b'')
        return self


    def iter(self):
        self.k = None
        self.i = -1
        self.l = 0
        return self.__iter__()


    def __next__(self):
        v = None
        try:
            v = self.k[self.i]
        except IndexError:
            raise StopIteration()
        self.i += 1
        return v


    def delete(self, k):
        fp = self.to_levelpath(k)
        os.unlink(fp)


    def to_levelsub(self, k, trunc_short=True):
        s = ''
        if len(k) == 0:
            if trunc_short:
                return self.base + '_'
            else:
                return self.base

        if isinstance(k, bytes):
            k = k.hex()
        else:
            bytes.fromhex(k)

        l = len(k)
        if l <= self.levels * 2 and trunc_short:
            #levels = len(k) - 1
            s = '_/' + k
        else:
            c = 0
            for i in range(self.levels):
                s += k[c:c+2] + '/'
                c += 2
            if c == l:
                s = s[:-1]
            else:
                s += k[c:]
        return s


    def to_levelpath(self, k, trunc_short=True):
        s = self.to_levelsub(k, trunc_short=trunc_short)
        return os.path.join(self.base, s)


    def start(self, write=True):
        pass


    def stop(self):
        pass


    def close(self):
        pass


    def flush(self):
        pass
