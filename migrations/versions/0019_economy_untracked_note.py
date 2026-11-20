"""説明文に「エコノミーは追跡番号なし。追跡が必要なら SpeedPAK Express を」と明記する

PSA・シングル・パック・バルクの説明文（編集済みも含む）で、SpeedPAK の一文が初期の文面のままなら置き換える。
改行コード（CRLF）の違いは無視して比較する。

Revision ID: 0019
Revises: 0018
"""
from alembic import op
import sqlalchemy as sa

revision = "0019"
down_revision = "0018"
branch_labels = None
depends_on = None

KEYS = ("psa.description", "single.description", "pack.description", "bulk.description")
OLD = "<li>eBay SpeedPAK Express is our fastest option and is fully tracked.</li>"
NEW = ("<li><b>Economy shipping does not include a tracking number.</b> If you need tracking, please choose "
       "eBay SpeedPAK Express (our fastest option, fully tracked).</li>")


def upgrade() -> None:
    conn = op.get_bind()
    rows = conn.execute(sa.text("SELECT key, body FROM templates WHERE key IN :keys")
                        .bindparams(sa.bindparam("keys", expanding=True)), {"keys": list(KEYS)}).fetchall()
    for key, body in rows:
        if body and OLD in body:
            conn.execute(sa.text("UPDATE templates SET body = :b WHERE key = :k"),
                         {"b": body.replace("\r\n", "\n").replace(OLD, NEW), "k": key})


def downgrade() -> None:
    pass
