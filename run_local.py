"""내 PC를 서버로 실행한다. start.bat이 이 파일을 부른다."""

import socket
import sys

import uvicorn

PORT = 7860


def lan_ip() -> str:
    """같은 와이파이의 다른 기기가 이 PC를 찾을 때 쓰는 주소."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))   # 실제로 보내지는 않고 주소만 알아낸다
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ip = lan_ip()
    line = "=" * 56
    print()
    print(line)
    print("  찬양 반주기 서버가 켜졌습니다.")
    print()
    print(f"  이 PC에서 열기  :  http://localhost:{PORT}")
    if ip != "127.0.0.1":
        print(f"  폰에서 열기     :  http://{ip}:{PORT}")
        print("  (폰이 이 PC와 같은 와이파이에 연결되어 있어야 합니다)")
    else:
        print("  와이파이에 연결되어 있지 않아 폰 주소를 찾지 못했습니다.")
    print()
    print("  끄려면 이 창을 닫으세요.")
    print(line)
    print()
    uvicorn.run("server.app:app", host="0.0.0.0", port=PORT, log_level="warning")


if __name__ == "__main__":
    main()
