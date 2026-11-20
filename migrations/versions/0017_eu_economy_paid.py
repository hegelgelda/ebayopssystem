"""欧州向けエコノミーを有料（$8）にし、スタンダード（$5）をやめる

全テンプレート（編集済みも含む）の欧州の送料の行を、そのままの文面のときだけ置き換える。
設定画面ですでに書き換えていれば何もしない。

Revision ID: 0017
Revises: 0016
"""
from alembic import op
import sqlalchemy as sa

revision = "0017"
down_revision = "0016"
branch_labels = None
depends_on = None

OLD = ("<li><b>Europe:</b> Economy International Shipping &ndash; <b>FREE</b> / Standard International Shipping "
       "&ndash; US $5.00 / eBay SpeedPAK Express &ndash; US $23.00 (US $5.00 for each additional item)</li>")
NEW = ("<li><b>Europe:</b> Economy International Shipping &ndash; US $8.00 / eBay SpeedPAK Express &ndash; "
       "US $23.00 (US $5.00 for each additional item)</li>")


def upgrade() -> None:
    conn = op.get_bind()
    for key, body in conn.execute(sa.text("SELECT key, body FROM templates")).fetchall():
        if body and OLD in body:
            conn.execute(sa.text("UPDATE templates SET body = :b WHERE key = :k"),
                         {"b": body.replace(OLD, NEW), "k": key})


def downgrade() -> None:
    pass
