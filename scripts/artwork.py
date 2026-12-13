"""Generate original geometric HOME Menu artwork without third-party images."""
from pathlib import Path
import struct
import zlib

DIST = Path(__file__).resolve().parents[1] / 'runtime/frontend-3ds/dist'
GLYPHS = {
    'M': ['10001','11011','10101','10001','10001','10001','10001'],
    'C': ['01111','10000','10000','10000','10000','10000','01111'],
    '2': ['01110','10001','00001','00010','00100','01000','11111'],
}

def png(path, width, height, scale):
    pixels = bytearray(bytes((12,17,30)) * width * height)
    def rect(x,y,w,h,color):
        for yy in range(max(0,y),min(height,y+h)):
            for xx in range(max(0,x),min(width,x+w)):
                i=(yy*width+xx)*3
                pixels[i:i+3]=bytes(color)
    rect(2,2,width-4,height-4,(246,187,83))
    rect(4,4,width-8,height-8,(24,33,51))
    x=(width-17*scale)//2
    y=(height-7*scale)//2
    for ch in 'MC2':
        for row,line in enumerate(GLYPHS[ch]):
            for col,bit in enumerate(line):
                if bit == '1': rect(x+col*scale,y+row*scale,scale,scale,(255,247,232))
        x+=6*scale
    def chunk(kind,data):
        return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)
    raw=b''.join(b'\0'+pixels[y*width*3:(y+1)*width*3] for y in range(height))
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',width,height,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))

if __name__ == '__main__':
    png(DIST/'icon.png',48,48,2)
    png(DIST/'banner.png',256,128,10)
