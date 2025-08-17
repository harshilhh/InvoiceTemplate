from flask import Flask, render_template, request
from datetime import datetime
import json

app = Flask(__name__)

@app.route("/invoice", methods=["GET", "POST"])
def invoice():
    data = request.get_json(silent=True) or request.args

    client_name = data.get("client_name", "")
    bill_no = data.get("bill_no", "")
    date = data.get("date", datetime.today().strftime("%d-%m-%Y"))

    items = data.get("items", [])
    if isinstance(items, str):
        try:
            items = json.loads(items)
        except:
            items = []

    total = 0
    for item in items:
        # Case 1: nested subitems
        if "subitems" in item:
            item_total = 0
            for sub in item.get("subitems", []):
                qty = float(sub.get("qty", 0))
                rate = float(sub.get("rate", 0))
                sub["amount"] = int(qty * rate)
                item_total += sub["amount"]
            item["item_total"] = int(item_total)   # ensure int
            item["amount"] = int(item_total)
            total += item_total
        else:
            # Case 2: flat item
            qty = float(item.get("qty", 0))
            rate = float(item.get("rate", 0))
            item["amount"] = int(qty * rate)
            item["item_total"] = item["amount"]
            total += qty * rate

    total = int(total)   # force integer
    discount = float(data.get("discount", 0))
    discount_value = int(total * discount / 100) if discount else 0
    final_total = int(total - discount_value)

    return render_template("invoice.html",
                           client_name=client_name,
                           bill_no=bill_no,
                           date=date,
                           items=items,
                           total=total,
                           discount=discount,
                           discount_value=discount_value,
                           final_total=final_total)

if __name__ == "__main__":
    app.run(debug=True)
