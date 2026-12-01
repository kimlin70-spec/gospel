# 찬양 반주기: 화면(web/)과 변환 서버(server/)를 한 컨테이너로 실행한다.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_ROOT_USER_ACTION=ignore

RUN apt-get update \
 && apt-get install -y --no-install-recommends libglib2.0-0 libgomp1 \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

# 인식 모델을 이미지에 미리 받아 둔다(첫 변환이 느려지지 않도록).
RUN homr --init

COPY server ./server
COPY web ./web

RUN useradd -m -u 1000 app && chown -R app:app /app
USER app

EXPOSE 7860
CMD ["sh", "-c", "uvicorn server.app:app --host 0.0.0.0 --port ${PORT:-7860}"]
