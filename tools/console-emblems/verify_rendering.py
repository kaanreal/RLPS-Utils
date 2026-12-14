"""Optional execution tests for the linked display code (requires unicorn).
Run from this directory or pass its path to Python. No game files needed.
Mocks only the final engine text setters. Does not contact RLPS.
"""
import json
import struct
from build_delta import SPEC, patch_bytes

cave = 0xbb3000
patches = patch_bytes(json.loads(SPEC.read_text(encoding="utf-8"))["patches"])
code = bytearray(0x1000)
for address, value in patches.items():
    if 0xb88400 <= address < 0xb89400:
        code[address - 0xb88400] = value

from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import *
mark=b'[actor:world/common/ui/menuuplay/uplay_uniticon.act]';badge=b'[actor:world/common/ui/menuuplay/rlps_vip_badge.act]';large=b'[actor:world/common/ui/menuuplay/rlps_vip_large.act]'
orange=b'[C:FFFFB077]';reset=b'[C:]'
cases=[(b'[C:FF42F545]DEV Developer[C:] '+mark,b'[C:FF42F545]Developer[C:]'),(mark+b'[C:FF42F545]DEV lookalike[C:]',b'[C:FF42F545]DEV lookalike[C:]'),(b'DEV lookalike',None),(b'TestPlayer',None),(mark+b'2sneaky',orange+b'2sneaky'+reset),(mark+b'LongUsername123456789',orange+b'LongUsername123456789'+reset),(mark+b'[C:FF00E1FF]TestPlayer[C:]',b'[C:FF00E1FF]TestPlayer[C:]'),(b'[C:ffe9ec9f]'+mark+b'[C:FF7B3FF7]CustomVIP[C:][C:]',b'[C:FF7B3FF7]CustomVIP[C:]'),(b'',None),(b'+100',None),(mark+b'[fx:name]bad',None),(mark+b'A'*250,None)]
pack=lambda n:struct.pack('<I',n)
tests=0
for ib in (0x400000,0x2400000):
 for mode,va,co in [('row',0x7a080c,0),('profile',0x7919e8,9),('recap',0x6965b3,0)]:
  entry=cave+{'row':0x3d0,'profile':0x500,'recap':0x590}[mode]
  assert cave<=entry<cave+len(code)
  for inp,expected in cases:
   for idx in ((0,1) if mode!='profile' else (0,)):
    u=Uc(UC_ARCH_X86,UC_MODE_32)
    for addr,length in [(ib+cave,0x1000),(ib+0x57f000,0x1000),(0x50000000,0x10000),(0x60000000,0x10000)]:u.mem_map(addr,length)
    u.mem_write(ib+cave,bytes(code))
    sp=0x50008000;obj=0x60001000;array=0x60002000;vt=0x60003000;arg=0x60004000;strp=0x60005000;stop=0x60006000;fn=0x60007000
    u.mem_write(sp,pack(stop)+(pack(arg) if mode=='profile' else pack(idx)+pack(arg)))
    u.mem_write(obj+0x20,pack(3)+pack(array));u.mem_write(obj,pack(vt));u.mem_write(vt+0x9c,pack(fn))
    u.mem_write(arg,struct.pack('<IIIII',strp,len(inp),len(inp),0,0));u.mem_write(strp,inp+b'\0')
    u.reg_write(UC_X86_REG_ESP,sp);u.reg_write(UC_X86_REG_ECX,obj)
    regs=(UC_X86_REG_EBX,UC_X86_REG_ESI,UC_X86_REG_EDI,UC_X86_REG_EBP);vals=(0x11111111,0x22222222,0x33333333,0x44444444)
    for reg,val in zip(regs,vals):u.reg_write(reg,val)
    calls=[]
    def on_code(uc,addr,n,user):
     if addr not in (ib+0x57fb30,fn):return
     esp=uc.reg_read(UC_X86_REG_ESP)
     if addr==fn:ret,a=struct.unpack('<II',uc.mem_read(esp,8));i=0;pop=8
     else:ret,i,a=struct.unpack('<III',uc.mem_read(esp,12));pop=12
     assert uc.reg_read(UC_X86_REG_ECX)==obj
     ptr,cap,n,flg,other=struct.unpack('<IIIII',uc.mem_read(a,20));data=bytes(uc.mem_read(ptr,n+1));assert data[-1]==0;calls.append((i,data[:-1]))
     uc.reg_write(UC_X86_REG_ESP,esp+pop);uc.reg_write(UC_X86_REG_EIP,ret)
    u.hook_add(UC_HOOK_CODE,on_code);u.emu_start(ib+entry,stop,count=50000)
    assert u.reg_read(UC_X86_REG_EIP)==stop and u.reg_read(UC_X86_REG_ESP)==sp+(8 if mode=='profile' else 12)
    assert [u.reg_read(x) for x in regs]==list(vals)
    isdev=inp.startswith(b'[C:FF42F545]DEV ') and inp.endswith(mark)
    if idx:want=[(idx,inp)]
    elif mode=='row':want=[(2,(badge.replace(b'rlps_vip_',b'rlps_dev_') if isdev else badge) if expected else b''),(0,expected if expected else inp)]
    elif mode=='profile':want=[(0,(large.replace(b"rlps_vip_",b"rlps_dev_") if isdev else large)+expected if expected else inp)]
    else:want=[(0,expected if expected else inp)]
    assert calls==want,(mode,inp,calls,want)
    assert bytes(u.mem_read(strp,len(inp)+1))==inp+b'\0'
    tests+=1

print('PASS', tests, 'linked rendering cases')
