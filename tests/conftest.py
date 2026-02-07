"""테스트 설정"""

import os

# 테스트 시 임시 DB 사용
os.environ.setdefault("DB_PATH", ":memory:")
