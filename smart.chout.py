from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs


def apply_promo_code(code, amount_after_tier):
    clean_code = code.strip().upper()

    if clean_code == "":
        return 0, "No promo code applied"
    elif clean_code == "SAVE10":
        promo_off = amount_after_tier * 0.10
        return promo_off, "Promo SAVE10 applied (10% extra off)"
    elif clean_code == "FLAT300":
        if amount_after_tier >= 1500:
            return 300, "Promo FLAT300 applied (PKR 300 off)"
        return 0, "FLAT300 requires PKR 1500+ after tier discount"
    else:
        return 0, f"Invalid promo code '{clean_code}'"


def calculate_smart_bill(items, tier, promo_code, express_delivery):
    # 1. Calculate subtotal and total item quantity using a basic for loop
    subtotal = 0
    total_qty = 0
    for item in items:
        subtotal += item["price"] * item["qty"]
        total_qty += item["qty"]

    # 2. Tier + bulk discount rules
    if tier == "vip":
        tier_discount_pct = 18
    elif tier == "member":
        tier_discount_pct = 10
    else:
        tier_discount_pct = 0

    bulk_discount_pct = 5 if total_qty >= 5 else 0
    total_discount_pct = tier_discount_pct + bulk_discount_pct

    tier_discount_amt = (subtotal * total_discount_pct) / 100
    after_tier = subtotal - tier_discount_amt

    # 3. Promo code rule
    promo_discount_amt, promo_note = apply_promo_code(promo_code, after_tier)
    net_items_total = max(0, after_tier - promo_discount_amt)

    # 4. Smart delivery calculation
    base_delivery = 250 + (total_qty * 25)
    free_delivery_threshold = 3000

    if net_items_total >= free_delivery_threshold:
        delivery_fee = 0
        delivery_note = "Free Standard Delivery unlocked!"
    else:
        delivery_fee = base_delivery
        delivery_note = "Standard delivery applied"

    if express_delivery:
        delivery_fee += 200
        delivery_note += " + Express (+PKR 200)"

    # 5. Smart savings tip
    if net_items_total < free_delivery_threshold:
        needed = round(free_delivery_threshold - net_items_total)
        smart_tip = f"PKR {needed} ka aur order karein toh Standard Delivery bilkul FREE ho jayegi!"
    elif promo_code.strip() == "":
        smart_tip = "Try promo code SAVE10 (10% off) ya FLAT300 (PKR 300 off on 1500+)."
    else:
        smart_tip = "Great! Tier discount, promo rule, aur delivery optimize ho chuke hain."

    final_total = net_items_total + delivery_fee

    return {
        "subtotal": round(subtotal),
        "total_qty": total_qty,
        "discount_pct": total_discount_pct,
        "tier_discount_amt": round(tier_discount_amt),
        "promo_discount_amt": round(promo_discount_amt),
        "promo_note": promo_note,
        "net_items_total": round(net_items_total),
        "delivery_fee": round(delivery_fee),
        "delivery_note": delivery_note,
        "final_total": round(final_total),
        "smart_tip": smart_tip,
    }


def render_page(data, items, tier, promo_code, express):
    # Build 4 simple item input rows using a loop
    item_rows_html = ""
    for i in range(4):
        name_val = items[i]["name"] if i < len(items) else ""
        price_val = items[i]["price"] if i < len(items) else ""
        qty_val = items[i]["qty"] if i < len(items) else ""
        item_rows_html += f"""
        <div class="item-grid">
            <input type="text" name="item_name" placeholder="Item {i+1}" value="{name_val}">
            <input type="number" name="item_price" min="0" step="any" placeholder="Price" value="{price_val}">
            <input type="number" name="item_qty" min="0" placeholder="Qty" value="{qty_val}">
        </div>
        """

    result_html = ""
    if data:
        result_html = f"""
        <div class="result-card">
            <div class="row"><span>Subtotal ({data['total_qty']} items)</span><strong>PKR {data['subtotal']}</strong></div>
            <div class="row discount"><span>Tier/Bulk Discount ({data['discount_pct']}%)</span><strong>- PKR {data['tier_discount_amt']}</strong></div>
            <div class="row discount"><span>{data['promo_note']}</span><strong>- PKR {data['promo_discount_amt']}</strong></div>
            <div class="row"><span>Net Items Total</span><strong>PKR {data['net_items_total']}</strong></div>
            <div class="row"><span>Delivery ({data['delivery_note']})</span><strong>PKR {data['delivery_fee']}</strong></div>
            <hr>
            <div class="row total"><span>Final Payable</span><strong>PKR {data['final_total']}</strong></div>
            <div class="tip-box">💡 {data['smart_tip']}</div>
        </div>
        """

    express_checked = "checked" if express else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Smart Checkout Calculator</title>
<style>
    * {{ box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }}
    body {{
        margin: 0; min-height: 100vh; display: grid; place-items: center;
        background: linear-gradient(135deg, #0f172a, #1e293b); color: #f8fafc; padding: 20px;
    }}
    .box {{
        width: 100%; max-width: 520px; background: rgba(30, 41, 59, 0.92);
        border: 1px solid rgba(148, 163, 184, 0.2); border-radius: 16px;
        padding: 24px; box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45);
    }}
    h2 {{ margin: 0 0 6px; font-size: 20px; }}
    p.sub {{ margin: 0 0 16px; color: #94a3b8; font-size: 13px; }}
    label {{ display: block; font-size: 13px; color: #cbd5e1; margin: 12px 0 6px; }}
    .item-grid {{
        display: grid; grid-template-columns: 2fr 1.2fr 0.8fr; gap: 8px; margin-bottom: 8px;
    }}
    .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
    input, select {{
        width: 100%; padding: 9px 11px; border-radius: 10px;
        border: 1px solid #334155; background: #0f172a; color: #f8fafc; font-size: 13.5px;
    }}
    .check-row {{ display: flex; align-items: center; gap: 8px; margin-top: 14px; }}
    .check-row input {{ width: auto; }}
    button {{
        width: 100%; margin-top: 16px; padding: 12px; border: none; border-radius: 10px;
        background: linear-gradient(90deg, #38bdf8, #818cf8); color: #0f172a;
        font-weight: 700; font-size: 15px; cursor: pointer;
    }}
    button:hover {{ opacity: 0.92; }}
    .result-card {{
        margin-top: 18px; padding: 16px; border-radius: 12px;
        background: #0f172a; border: 1px solid #334155;
    }}
    .row {{ display: flex; justify-content: space-between; gap: 10px; margin: 8px 0; font-size: 13.5px; }}
    .discount strong {{ color: #4ade80; }}
    .total {{ font-size: 17px; color: #38bdf8; }}
    hr {{ border: none; border-top: 1px solid #1e293b; margin: 10px 0; }}
    .tip-box {{
        margin-top: 12px; padding: 10px 12px; border-radius: 8px;
        background: rgba(56, 189, 248, 0.12); color: #bae6fd; font-size: 12.5px;
    }}
</style>
</head>
<body>
<div class="box">
    <h2>Smart Checkout Calculator</h2>
    <p class="sub">Multi-Item Cart + Tier &amp; Promo Rules + Smart Delivery</p>
    <form method="POST">
        <label>Cart Items (Name / Price PKR / Qty)</label>
        {item_rows_html}

        <div class="two-col">
            <div>
                <label>Customer Tier</label>
                <select name="tier">
                    <option value="regular" {"selected" if tier == "regular" else ""}>Regular (0%)</option>
                    <option value="member" {"selected" if tier == "member" else ""}>Member (10%)</option>
                    <option value="vip" {"selected" if tier == "vip" else ""}>VIP (18%)</option>
                </select>
            </div>
            <div>
                <label>Promo Code</label>
                <input type="text" name="promo_code" placeholder="SAVE10 or FLAT300" value="{promo_code}">
            </div>
        </div>

        <div class="check-row">
            <input type="checkbox" id="express" name="express" {express_checked}>
            <label for="express" style="margin:0;">Express Delivery (+PKR 200)</label>
        </div>

        <button type="submit">Calculate Smart Total</button>
    </form>
    {result_html}
</div>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        sample_items = [
            {"name": "Wireless Mouse", "price": 1500, "qty": 1},
            {"name": "USB-C Cable", "price": 450, "qty": 2},
        ]
        html = render_page(None, sample_items, "member", "", False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html)))
        self.end_headers()
        self.wfile.write(html)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        params = parse_qs(body)

        names = params.get("item_name", [])
        prices = params.get("item_price", [])
        qtys = params.get("item_qty", [])

        # Collect valid item rows using a basic loop
        form_items = []
        valid_items = []
        for i in range(max(len(names), len(prices), len(qtys))):
            n = names[i].strip() if i < len(names) else ""
            p_raw = prices[i].strip() if i < len(prices) else ""
            q_raw = qtys[i].strip() if i < len(qtys) else ""

            form_items.append({"name": n, "price": p_raw, "qty": q_raw})

            if p_raw != "" and q_raw != "":
                price_val = float(p_raw)
                qty_val = int(q_raw)
                if price_val > 0 and qty_val > 0:
                    valid_items.append({"name": n or f"Item {i+1}", "price": price_val, "qty": qty_val})

        tier = params.get("tier", ["regular"])[0]
        promo_code = params.get("promo_code", [""])[0]
        express = "express" in params

        result = calculate_smart_bill(valid_items, tier, promo_code, express)
        html = render_page(result, form_items, tier, promo_code, express).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html)))
        self.end_headers()
        self.wfile.write(html)


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), Handler)
    print("Running at http://127.0.0.1:8000 ...")
    server.serve_forever()