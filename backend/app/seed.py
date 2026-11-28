from app.db import 连接
from app.modules.tip_14_mount_snapshot_pin import HASH_ALG, 申请钉字段

STUBS = [
    "绑定递归",
    "传播切换撕裂",
    "忙点半截卸载",
    "跨名空间窥视",
    "只读叠写",
    "卸载序闸",
    "循环挂载检出",
    "延迟卸载",
    "挂载命名冲突",
    "根转移可见性",
    "叠挂覆盖裁决",
    "传播涟漪拒卸",
    "名空间冻结写闸",
    # "挂载快照钉" 已由 tip_14 落地，不再是空桩
    "忙点继承",
    "卸载回声账",
    "只读升格窗",
    "窥视审计链",
]

建表 = """
CREATE TABLE IF NOT EXISTS 名空间册 (
  名空间键 TEXT PRIMARY KEY,
  别名 TEXT NOT NULL,
  类型 TEXT NOT NULL DEFAULT '主机',
  说明 TEXT NOT NULL DEFAULT '',
  入册时 TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS 挂载账 (
  挂载号 TEXT PRIMARY KEY,
  名空间键 TEXT NOT NULL,
  源路径 TEXT NOT NULL,
  目标路径 TEXT NOT NULL,
  模式 TEXT NOT NULL DEFAULT 'bind',
  传播 TEXT NOT NULL DEFAULT 'private',
  状态 TEXT NOT NULL DEFAULT '已挂',
  只读 INTEGER NOT NULL DEFAULT 0,
  申请时 TEXT NOT NULL,
  卸载时 TEXT NOT NULL DEFAULT '',
  说明 TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS 忙点闸 (
  忙点号 TEXT PRIMARY KEY,
  挂载号 TEXT NOT NULL,
  占用说明 TEXT NOT NULL DEFAULT '',
  状态 TEXT NOT NULL DEFAULT '占用',
  占用时 TEXT NOT NULL,
  释放时 TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS 空桩 (
  名 TEXT PRIMARY KEY,
  状态 TEXT NOT NULL DEFAULT '空桩'
);
CREATE TABLE IF NOT EXISTS 钉审计 (
  流水号 TEXT PRIMARY KEY,
  挂载号 TEXT NOT NULL,
  事件 TEXT NOT NULL,
  申请传播 TEXT NOT NULL DEFAULT '',
  冻结传播 TEXT NOT NULL DEFAULT '',
  当前传播 TEXT NOT NULL DEFAULT '',
  读世代 INTEGER NOT NULL DEFAULT 0,
  解释来源 TEXT NOT NULL DEFAULT '',
  结果 TEXT NOT NULL DEFAULT '',
  时 TEXT NOT NULL
);
"""

# tip_14 挂载快照钉：挂冻结传播列与读世代实体，同票落账
钉列 = {
    "钉法": "TEXT NOT NULL DEFAULT '冻结列'",
    "冻结传播": "TEXT NOT NULL DEFAULT ''",
    "读世代": "INTEGER NOT NULL DEFAULT 0",
    "读快照哈希": "TEXT NOT NULL DEFAULT ''",
    "hash_alg": f"TEXT NOT NULL DEFAULT '{HASH_ALG}'",
}


def 初始化库() -> None:
    with 连接() as c:
        c.executescript(建表)
        既有列 = {r["name"] for r in c.execute("PRAGMA table_info(挂载账)").fetchall()}
        for 列, 声明 in 钉列.items():
            if 列 not in 既有列:
                c.execute(f"ALTER TABLE 挂载账 ADD COLUMN {列} {声明}")
        # 旧库已挂/已卸行回填：按冻结列臂补钉，申请瞬间值取当前传播（冻结列不可变首值）
        待补 = c.execute(
            "SELECT * FROM 挂载账 WHERE 读快照哈希=''"
        ).fetchall()
        for r in 待补:
            钉 = 申请钉字段(r["挂载号"], r["目标路径"], r["传播"], "冻结列")
            c.execute(
                """UPDATE 挂载账 SET 钉法=?, 冻结传播=?, 读世代=?, 读快照哈希=?, hash_alg=?
                   WHERE 挂载号=?""",
                (
                    钉["钉法"],
                    钉["冻结传播"],
                    钉["读世代"],
                    钉["读快照哈希"],
                    钉["hash_alg"],
                    r["挂载号"],
                ),
            )
        c.execute("DELETE FROM 空桩 WHERE 名='挂载快照钉'")
        for n in STUBS:
            c.execute("INSERT OR IGNORE INTO 空桩(名) VALUES (?)", (n,))
        c.commit()
