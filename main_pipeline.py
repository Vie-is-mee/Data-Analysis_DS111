"""DS111 · Chạy toàn bộ quy trình dữ liệu TV1 bằng một lệnh (M1-14).

    python -X utf8 main_pipeline.py --help

Logic nằm ở ``src/data/main_pipeline.py``; file này chỉ để gọi từ gốc repo.
"""

from src.data.main_pipeline import main

if __name__ == "__main__":
    raise SystemExit(main())
