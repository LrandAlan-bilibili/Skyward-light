import gzip, struct, hashlib, os
import sys
base, bin_path, out = sys.argv[1:]

def align(n,p=4): return (n+p-1)//p*p
def u32(buf,off): return struct.unpack_from('<I',buf,off)[0]
base_bytes=open(base,'rb').read()
kernel_len=u32(base_bytes,8); old_rd_len=u32(base_bytes,16)
kernel_off=2048; rd_off=kernel_off+align(kernel_len,2048); old_end=rd_off+old_rd_len
dtb_off=align(old_end,2048); dtb_len=u32(base_bytes,1648); dtb=base_bytes[dtb_off:dtb_off+dtb_len]
raw=gzip.decompress(base_bytes[rd_off:old_end]); replacement=open(bin_path,'rb').read()

def parse_entries(src):
    entries=[]; pos=0
    while True:
        if src[pos:pos+6] != b'070701': raise ValueError(f'bad cpio magic at {pos}')
        h=[int(src[j:j+8],16) for j in range(pos+6,pos+110,8)]
        size=h[6]; namesz=h[11]
        name_start=pos+110; name_end=name_start+namesz
        if namesz < 1 or src[name_end-1:name_end] != b'\0': raise ValueError(f'bad name at {pos}')
        name=src[name_start:name_end-1].decode()
        data_start=align(name_end,4); data_end=data_start+size
        if data_end>len(src): raise ValueError(f'truncated data {name}')
        entries.append((h,name,src[data_start:data_end]))
        pos=align(data_end,4)
        if name=='TRAILER!!!':
            if any(src[pos:]): raise ValueError('nonzero data after trailer')
            return entries

def emit(entries):
    outbuf=bytearray()
    for h,name,data in entries:
        nb=name.encode()+b'\0'; hh=h[:]; hh[6]=len(data); hh[11]=len(nb)
        outbuf += b'070701'+b''.join(('%08x'%v).encode() for v in hh)+nb
        outbuf += b'\0'*(align(len(outbuf),4)-len(outbuf))
        outbuf += data
        outbuf += b'\0'*(align(len(outbuf),4)-len(outbuf))
    return bytes(outbuf)

entries=parse_entries(raw)
indexes=[i for i,e in enumerate(entries) if e[1]=='system/bin/recovery']
if len(indexes)!=1: raise ValueError(f'recovery count {len(indexes)}')
i=indexes[0]; h,name,_=entries[i]; entries[i]=(h,name,replacement)
newraw=emit(entries)
# Validate reconstructed cpio and exact Recovery payload before compression.
checked=parse_entries(newraw)
found=[data for _,name,data in checked if name=='system/bin/recovery']
if found != [replacement]: raise ValueError('recovery payload roundtrip mismatch')
if len(checked)!=len(entries) or checked[-1][1]!='TRAILER!!!': raise ValueError('cpio entry/trailer validation failed')
# Regenerate gzip from the corrected cpio using ARM64 libdeflate level 12.
import ctypes as ct
lib=ct.CDLL('libdeflate.so.0'); lib.libdeflate_alloc_compressor.restype=ct.c_void_p
comp=lib.libdeflate_alloc_compressor(12); src=ct.create_string_buffer(newraw); dst=ct.create_string_buffer(len(newraw)+1024)
lib.libdeflate_gzip_compress.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_size_t,ct.c_void_p,ct.c_size_t]; lib.libdeflate_gzip_compress.restype=ct.c_size_t
rd_len=lib.libdeflate_gzip_compress(comp,src,len(newraw),dst,len(dst))
if not rd_len: raise ValueError('libdeflate compression failed')
rd=dst.raw[:rd_len]
if gzip.decompress(rd)!=newraw: raise ValueError('compressed cpio roundtrip mismatch')
header=bytearray(base_bytes[:2048]); struct.pack_into('<I',header,16,len(rd))
digest=hashlib.sha1()
for part in (base_bytes[2048:2048+kernel_len],rd,b'',b'',dtb):
    digest.update(part); digest.update(struct.pack('<I',len(part)))
header[576:596]=digest.digest()
image=header+base_bytes[2048:rd_off]+rd.ljust(align(len(rd),2048),b'\0')+dtb
if len(image)>len(base_bytes): raise ValueError(f'image overflow {len(image)} > {len(base_bytes)}')
image=image.ljust(len(base_bytes),b'\0')
# Avoid replacing a prior artifact; write only after all in-memory checks pass.
with open(out,'xb') as f: f.write(image)
print('entries',len(checked),'cpio_bytes',len(newraw),'ramdisk_bytes',len(rd),'image_bytes',len(image))
print('recovery_bytes',len(replacement),'recovery_sha256',hashlib.sha256(replacement).hexdigest())
print('image_sha256',hashlib.sha256(image).hexdigest())
