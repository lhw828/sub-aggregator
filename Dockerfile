FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# 输出目录
RUN mkdir -p /app/output

# 默认循环模式，每6小时运行
CMD ["python", "main.py", "--loop", "--interval", "6"]
