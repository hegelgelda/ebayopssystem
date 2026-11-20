"""編集済みのテンプレートでも、FedEx/DHL（送料無料）の配送欄を米国＋欧州の配送欄に置き換える

PSA・シングル・パック・バルクは配送ポリシー「Torelis Single US + EU」を使うが、設定画面で編集した
テンプレート（version > 1）は以前の移行で置き換わらず、説明文が FedEx/DHL のままになっていた。
配送欄が初期の文面のまま残っている場合だけ置き換え、ほかの編集はそのまま残す。
支払い欄の「追跡番号を登録」の一文も、過去のどの文面でも新しい文に揃える。
改行コード（ブラウザで保存すると CRLF になる）の違いは無視して比較する。

Revision ID: 0018
Revises: 0017
"""
from alembic import op
import sqlalchemy as sa

revision = "0018"
down_revision = "0017"
branch_labels = None
depends_on = None

KEYS = ("psa.description", "single.description", "pack.description", "bulk.description")

EXPRESS = (
    "<h3>Shipping</h3>\n<ul>\n"
    "  <li>All items ship from Japan within {{ handling_days }} business days of cleared payment.</li>\n"
    "  <li>We ship exclusively via FedEx or DHL Express. <b>A tracking number is provided for every order</b> and "
    "uploaded to eBay as soon as your item ships, so you can follow your package all the way to your door. "
    "Typical delivery is 3&ndash;7 business days after dispatch.</li>\n"
    "  <li>Shipping is FREE to all supported destinations.</li>\n"
    "  <li><b>Import duties and taxes are included (DDP).</b> You will not be charged anything on delivery.</li>\n"
    "  <li>We do not ship to PO Boxes or APO/FPO addresses. Please provide a physical address and a valid phone "
    "number for the courier.</li>\n"
    "  <li>Each item is packed individually and securely. Combined shipping discounts are not available.</li>\n"
    "  <li>Delivery times are estimates and may vary due to customs clearance or carrier delays.</li>\n</ul>\n"
)
US_EU = (
    "<h3>Shipping</h3>\n<ul>\n"
    "  <li>All items ship from Japan within {{ handling_days }} business days of cleared payment.</li>\n"
    "  <li>We ship to the <b>United States</b> and <b>Europe</b>. Choose your shipping service at checkout:\n"
    "    <ul>\n"
    "      <li><b>Europe:</b> Economy International Shipping &ndash; US $8.00 / eBay SpeedPAK Express &ndash; "
    "US $23.00 (US $5.00 for each additional item)</li>\n"
    "      <li><b>United States:</b> Economy Shipping from outside US &ndash; US $10.00 / eBay SpeedPAK Express "
    "&ndash; US $32.00</li>\n"
    "    </ul>\n"
    "    The estimated delivery date for each service is shown in the shipping section of this listing.</li>\n"
    "  <li><b>Import duties and taxes are included (DDP).</b> You will not have to pay anything after checkout or "
    "on delivery.</li>\n"
    "  <li>eBay SpeedPAK Express is our fastest option and is fully tracked.</li>\n"
    "  <li>We do not ship to PO Boxes or APO/FPO addresses. Please provide a full physical address and a valid "
    "phone number.</li>\n"
    "  <li>Delivery times are estimates and may vary due to customs clearance or postal delays.</li>\n</ul>\n"
)
_PAY = "Orders ship within {{ handling_days }} business days after payment is confirmed"
_TRACKED = ". For tracked services, the tracking number is uploaded to eBay at dispatch"
_ALWAYS = ", and your tracking number will be uploaded to eBay at dispatch"
PAYMENT_OLD = [_PAY + "{% if category " + cond + " %}" + _TRACKED + "{% else %}" + _ALWAYS + "{% endif %}."
               for cond in ("== 'single'", "in ('single', 'pack')", "in ('single', 'pack', 'bulk')",
                            "in ('psa', 'single', 'pack', 'bulk')")] + [_PAY + _ALWAYS + "."]
PAYMENT_NEW = _PAY + _TRACKED + "."


def upgrade() -> None:
    conn = op.get_bind()
    for key, body in conn.execute(sa.text("SELECT key, body FROM templates WHERE key IN :keys")
                                  .bindparams(sa.bindparam("keys", expanding=True)), {"keys": list(KEYS)}).fetchall():
        if not body:
            continue
        new = body.replace("\r\n", "\n")
        new = new.replace(EXPRESS, US_EU)
        for old in PAYMENT_OLD:
            new = new.replace(old, PAYMENT_NEW)
        if new != body.replace("\r\n", "\n"):
            conn.execute(sa.text("UPDATE templates SET body = :b WHERE key = :k"), {"b": new, "k": key})


def downgrade() -> None:
    pass
