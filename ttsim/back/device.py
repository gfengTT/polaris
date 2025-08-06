#!/usr/bin/env python
# SPDX-FileCopyrightText: (C) 2025 Tenstorrent AI ULC
# SPDX-License-Identifier: Apache-2.0

from enum import Enum, auto
from functools import lru_cache

from typing import Tuple

class ACT(Enum):
    '''Architecture Component Type
    '''
    MEMORY  = auto()
    NOC     = auto()
    COMPUTE = auto()

    @classmethod
    def enumvalue(cls, s:str):
        return ACT[s.upper()]

    @property
    @lru_cache(3)
    def cname(self)->str:
        return self.name.lower()

class Component:
    '''Base class for Architecture Components
    '''
    def __init__(self, name: str, atype: ACT, **kwargs):
        self.name             = name
        self.type             = atype
        return

    def __str__(self):
        return f"{self.name} type={self.type}"


class MEMORY(Component):
    def __init__(self, name, **kwargs):
        super().__init__(name, ACT.MEMORY, **kwargs)
        self.size = kwargs.get('size')
        return

    def __str__(self):
        return f"MEMORY " + super().__str__() + f" size={self.size:,d}B"


class NOC(Component):
    def __init__(self, name, **kwargs):
        super().__init__(name, ACT.NOC, **kwargs)
        self.nrows, self.ncols = kwargs.get('grid') #type: ignore
        return

    def __str__(self):
        return f"NOC " + super().__str__() + f" nrows={self.nrows}, ncols={self.ncols}"


class PE(Component):
    def __init__(self, name, **kwargs):
        super().__init__(name, ACT.COMPUTE, **kwargs)
        return

    def __str__(self):
        return f"PE " + super().__str__()

class TTDevice:
    def __init__(self, name, **kwargs):
        self.name     = name
        self.mem_size = kwargs.get('mem_size', 2**30)
        self.noc_grid = kwargs.get('noc_grid', (4,8))
        self.l1_size  = kwargs.get('l1_size',  2**22)
        self.reg_size = kwargs.get('reg_size', 2**10)

        #components
        self.mem    = MEMORY(name + '.mem', size=self.mem_size)
        self.l1     = MEMORY(name + '.l1', size=self.l1_size)
        self.reg    = MEMORY(name + '.reg', size=self.reg_size)
        self.noc    = NOC(name + '.noc', grid=self.noc_grid)
        self.pe     = PE(name + '.pe')
        self.arch   = [self.mem, self.noc, self.l1, self.reg, self.pe]
        self.levels = len(self.arch)
        return

    def __str__(self):
        return "\n".join(f"{a}" for a in self.arch)

    def __getitem__(self, i):
        return self.arch[i]


if __name__ == '__main__':
    wh = TTDevice('wh')
    print(wh)
