#!/usr/bin/env python3
"""Minimal Telink TC32 disassembler (Thumb-1 derived ISA).
Opcode table transcribed from the arm-dis style format strings used by tc32-elf-objdump."""
import sys

T16 = [
 # 0x46c0 is NOT a nop on TC32 (it is tstorerb r0,[r0,#27]); real nop is 0x06c0
 (0x0000,0xffc0,'tand %0-2r, %3-5r'),
 (0x0040,0xffc0,'txor %0-2r, %3-5r'),
 (0x0080,0xffc0,'tshftl %0-2r, %3-5r'),
 (0x00c0,0xffc0,'tshftr %0-2r, %3-5r'),
 (0x0100,0xffc0,'tasr %0-2r, %3-5r'),
 (0x0140,0xffc0,'taddc %0-2r, %3-5r'),
 (0x0180,0xffc0,'tsubc %0-2r, %3-5r'),
 (0x01c0,0xffc0,'trotr %0-2r, %3-5r'),
 (0x0200,0xffc0,'tnand %0-2r, %3-5r'),
 (0x0240,0xffc0,'tneg %0-2r, %3-5r'),
 (0x0280,0xffc0,'tcmp %0-2r, %3-5r'),
 (0x02c0,0xffc0,'tcmpn %0-2r, %3-5r'),
 (0x0300,0xffc0,'tor %0-2r, %3-5r'),
 (0x0340,0xffc0,'tmul %0-2r, %3-5r'),
 (0x0380,0xffc0,'tbclr %0-2r, %3-5r'),
 (0x03c0,0xffc0,'tmovn %0-2r, %3-5r'),
 (0x6bc0,0xfff8,'tmcsr %0-2r'),
 (0x6bc8,0xfff8,'tmrcs %0-2r'),
 (0x6bd0,0xfff8,'tmssr %0-2r'),
 (0x6bd8,0xfff8,'tmrss %0-2r'),
 (0x6800,0xfe00,'treti %O'),
 (0x6000,0xff80,'tadd sp, #%0-6W'),
 (0x6080,0xff80,'tsub sp, #%0-6W'),
 (0x0700,0xff80,'tjex %S'),
 (0x0400,0xff00,'tadd %D, %S'),
 (0x0500,0xff00,'tcmp %D, %S'),
 (0x0600,0xff00,'tmov %D, %S'),
 (0x6400,0xfe00,'tpush %N'),
 (0x6c00,0xfe00,'tpop %O'),
 (0xe800,0xfe00,'tadd %0-2r, %3-5r, %6-8r'),
 (0xea00,0xfe00,'tsub %0-2r, %3-5r, %6-8r'),
 (0xec00,0xfe00,'tadd %0-2r, %3-5r, #%6-8d'),
 (0xee00,0xfe00,'tsub %0-2r, %3-5r, #%6-8d'),
 (0x1200,0xfe00,'tstorerh %0-2r, [%3-5r, %6-8r]'),
 (0x1a00,0xfe00,'tloadrh %0-2r, [%3-5r, %6-8r]'),
 (0x1600,0xf600,'tloadrs%11?hb %0-2r, [%3-5r, %6-8r]'),
 (0x1000,0xfa00,"tstorer%10'b %0-2r, [%3-5r, %6-8r]"),
 (0x1800,0xfa00,"tloadr%10'b %0-2r, [%3-5r, %6-8r]"),
 (0xf000,0xf800,'tshftl %0-2r, %3-5r, #%6-10d'),
 (0xf800,0xf800,'tshftr %0-2r, %3-5r, %s'),
 (0xe000,0xf800,'tasr %0-2r, %3-5r, %s'),
 (0xa000,0xf800,'tmov %8-10r, #%0-7d'),
 (0xa800,0xf800,'tcmp %8-10r, #%0-7d'),
 (0xb000,0xf800,'tadd %8-10r, #%0-7d'),
 (0xb800,0xf800,'tsub %8-10r, #%0-7d'),
 (0x0800,0xf800,'tloadr %8-10r, [pc, #%0-7W] ; %0-7a'),
 (0x5000,0xf800,'tstorer %0-2r, [%3-5r, #%6-10W]'),
 (0x5800,0xf800,'tloadr %0-2r, [%3-5r, #%6-10W]'),
 (0x4000,0xf800,'tstorerb %0-2r, [%3-5r, #%6-10d]'),
 (0x4800,0xf800,'tloadrb %0-2r, [%3-5r, #%6-10d]'),
 (0x2000,0xf800,'tstorerh %0-2r, [%3-5r, #%6-10H]'),
 (0x2800,0xf800,'tloadrh %0-2r, [%3-5r, #%6-10H]'),
 (0x3000,0xf800,'tstorer %8-10r, [sp, #%0-7W]'),
 (0x3800,0xf800,'tloadr %8-10r, [sp, #%0-7W]'),
 (0x7000,0xf800,'tadd %8-10r, pc, #%0-7W ; %0-7a'),
 (0x7800,0xf800,'tadd %8-10r, sp, #%0-7W'),
 (0xd000,0xf800,'tstorem %8-10r!, %M'),
 (0xd800,0xf800,'tloadm %8-10r!, %M'),
 (0xcf00,0xff00,'tserv %0-7d'),
 (0xc000,0xf000,'tj%8-11c %0-7B'),
 (0x8000,0xf800,'tj %0-10B'),
]
CONDS=['eq','ne','cs','cc','mi','pl','vs','vc','hi','ls','ge','lt','gt','le','al','nv']
REGS=['r0','r1','r2','r3','r4','r5','r6','r7','r8','r9','r10','r11','r12','sp','lr','pc']

def bits(v,lo,hi): return (v>>lo)&((1<<(hi-lo+1))-1)
def sext(v,n): return v-(1<<n) if v&(1<<(n-1)) else v

def reglist(v,extra=None):
    r=[REGS[i] for i in range(8) if v&(1<<i)]
    if extra and v&0x100: r.append(extra)
    return '{'+', '.join(r)+'}'

def fmt(f,v,pc):
    out=[];i=0;info={}
    while i<len(f):
        c=f[i]
        if c!='%': out.append(c);i+=1;continue
        i+=1;c=f[i]
        if c=='N': out.append(reglist(v,'lr'));i+=1;continue
        if c=='O': out.append(reglist(v,'pc'));i+=1;continue
        if c=='M': out.append(reglist(v));i+=1;continue
        if c=='D': out.append(REGS[(v&7)|((v>>4)&8)]);i+=1;continue
        if c=='S': out.append(REGS[(v>>3)&15]);i+=1;continue
        if c=='s':
            s=bits(v,6,10); out.append('#%d'%(s or 32)); i+=1;continue
        j=i
        while f[j].isdigit() or f[j]=='-': j+=1
        rng=f[i:j]; code=f[j]
        lo,hi=(map(int,rng.split('-')) if '-' in rng else (int(rng),int(rng)))
        val=bits(v,lo,hi)
        if code=='r': out.append(REGS[val])
        elif code=='d': out.append(str(val))
        elif code=='W': out.append(hex(val*4))
        elif code=='H': out.append(hex(val*2))
        elif code=='c': out.append(CONDS[val])
        elif code=='a':
            a=((pc+4)&~3)+val*4; info['lit']=a; out.append('[%#x]'%a)
        elif code=='B':
            n=hi-lo+1; t=pc+4+sext(val,n)*2; info['br']=t; out.append('%#x'%t)
        elif code=='?':
            out.append(f[j+1] if val else f[j+2]); j+=2
        elif code=="'":
            if val: out.append(f[j+1])
            j+=1
        i=j+1
    return ''.join(out),info

def dis1(d,pc,base=0):
    o=pc-base
    if o+2>len(d): return None
    h=d[o]|(d[o+1]<<8)
    if (h&0xf800)==0x9000 and o+4<=len(d):
        h2=d[o+2]|(d[o+3]<<8)
        if (h2&0xf800)==0x9800 or (h2&0xd000)==0xc000:
            off=sext(((h&0x7ff)<<12)|((h2&0x7ff)<<1),23)
            t=pc+4+off
            name='tjl' if (h2&0xf800)==0x9800 else 'tjlex'
            return 4,'%s %#x'%(name,t),{'call':t},(h<<16)|h2
    for val,mask,f in T16:
        if h&mask==val:
            s,info=fmt(f,h,pc); return 2,s,info,h
    return 2,'.hword %#06x'%h,{},h

if __name__=='__main__':
    data=open(sys.argv[1],'rb').read()
    start=int(sys.argv[2],0); end=int(sys.argv[3],0)
    pc=start
    while pc<end:
        n,s,info,raw=dis1(data,pc)
        extra=''
        if 'lit' in info and info['lit']+4<=len(data):
            extra='  =%#x'%int.from_bytes(data[info['lit']:info['lit']+4],'little')
        print('%06x: %-9s %s%s'%(pc,('%08x'%raw if n==4 else '%04x'%raw),s,extra))
        pc+=n
