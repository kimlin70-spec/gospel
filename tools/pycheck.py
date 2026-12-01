"""이 파이썬으로 인식 엔진을 설치할 수 있는지 확인한다(64비트, 3.10~3.13)."""
import struct
import sys

ok = (3, 10) <= sys.version_info[:2] <= (3, 13) and struct.calcsize("P") == 8
sys.exit(0 if ok else 1)
