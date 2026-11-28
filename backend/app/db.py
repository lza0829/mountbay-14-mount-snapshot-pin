import os
import sqlite3
from pathlib import Path

数据目录 = Path(os.environ.get("数据目录", Path(__file__).resolve().parent.parent / "data"))
预置目录 = Path(
    os.environ.get("预置目录")
    or (Path(__file__).resolve().parent.parent.parent / "fixtures")
)
库路径 = 数据目录 / "载界.db"


def 连接() -> sqlite3.Connection:
    数据目录.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(库路径, timeout=3.0)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    # tip_14：改传播与读裁决同票抢预留锁，WAL+忙等让抢锁方失败闭而不是串读
    c.execute("PRAGMA journal_mode = WAL")
    c.execute("PRAGMA busy_timeout = 3000")
    return c
