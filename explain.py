"""Why did sales change? and a ranked list of actions.

Everything here is plain pandas arithmetic on the uploaded file. Nothing is guessed:
each sentence on the page is built from a number calculated below.

analyse_change(df)         -> language-neutral numbers (saved in the cache)
build_actions(df, result)  -> language-neutral action items (saved in the cache)
why_text(...), actions_text(...) -> sentences in English or Tamil, built when the page is shown
"""
import pandas as pd

import explain_ta  # noqa: F401  (adds the Tamil sentences to translate.TA)
from translate import tr, MONTHS_TA

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MIN_SHARE = 0.10        # a reason must explain at least 10% of the change to be listed
FLAT_PCT = 2.0          # changes smaller than this are called "about the same"
WIN_BACK_RATES = {"At-risk": 0.10, "About to sleep": 0.10, "Lost": 0.03}   # assumptions, shown on the page


def _cid(x):
    try:
        f = float(x)
        return str(int(f)) if f == int(f) else str(x)
    except (TypeError, ValueError):
        return str(x)


# ------------------------------------------------------------------ numbers
def analyse_change(df):
    """Compare the latest full month with the month before it."""
    need = {"InvoiceDate", "InvoiceNo", "TotalPrice"}
    if not need <= set(df.columns):
        return {"ok": False, "reason": "nodata"}
    d = df.copy()
    d["Month"] = d["InvoiceDate"].dt.to_period("M")
    first_ts, last_ts = d["InvoiceDate"].min(), d["InvoiceDate"].max()
    valid = sorted(d["Month"].unique())
    partial_last = None
    if valid and last_ts.day < last_ts.days_in_month - 2:      # last month is unfinished
        partial_last = str(valid[-1])
        valid = valid[:-1]
    if valid and first_ts.day > 3 and valid[0] == first_ts.to_period("M"):   # file starts mid-month
        valid = valid[1:]
    if len(valid) < 2:
        return {"ok": False, "reason": "short", "n": len(valid)}
    cur = valid[-1]
    prev = cur - 1
    if prev not in valid:
        return {"ok": False, "reason": "gap", "cur": str(cur)}

    c, p = d[d["Month"] == cur], d[d["Month"] == prev]
    cur_total, prev_total = float(c["TotalPrice"].sum()), float(p["TotalPrice"].sum())
    if prev_total <= 0:
        return {"ok": False, "reason": "gap", "cur": str(cur)}
    delta = cur_total - prev_total
    n_c, n_p = int(c["InvoiceNo"].nunique()), int(p["InvoiceNo"].nunique())
    aov_c, aov_p = cur_total / max(n_c, 1), prev_total / max(n_p, 1)

    out = {
        "ok": True, "cur": str(cur), "prev": str(prev), "partial_last": partial_last,
        "cur_total": cur_total, "prev_total": prev_total, "delta": delta,
        "pct": delta / prev_total * 100,
        # more orders or bigger orders? (the two effects add up to the whole change)
        "orders": {"cur": n_c, "prev": n_p, "effect": (n_c - n_p) * aov_p},
        "basket": {"cur": aov_c, "prev": aov_p, "effect": n_c * (aov_c - aov_p)},
        "days": {"cur": int(c["InvoiceDate"].dt.normalize().nunique()),
                 "prev": int(p["InvoiceDate"].dt.normalize().nunique())},
        "customers": None, "products": None, "stock": None, "last_year": None,
        "has_stock_col": "Stock" in d.columns,
    }

    # same month a year earlier, only if the file has it
    ly = cur - 12
    if ly in valid:
        ly_total = float(d.loc[d["Month"] == ly, "TotalPrice"].sum())
        if ly_total > 0:
            out["last_year"] = {"month": str(ly), "total": ly_total,
                                "pct": (cur_total - ly_total) / ly_total * 100}

    # ---- customers: stopped / new / kept buying / no customer ID (adds up to the whole change)
    if "CustomerID" in d.columns and d["CustomerID"].notna().any():
        kc, kp = c.dropna(subset=["CustomerID"]), p.dropna(subset=["CustomerID"])
        sc, sp = kc.groupby("CustomerID")["TotalPrice"].sum(), kp.groupby("CustomerID")["TotalPrice"].sum()
        lost, new = sp.index.difference(sc.index), sc.index.difference(sp.index)
        both = sp.index.intersection(sc.index)
        earlier = d[d["Month"] < prev].dropna(subset=["CustomerID"]).groupby("CustomerID")["Month"].nunique()
        regulars = [i for i in lost if earlier.get(i, 0) >= 1]    # also bought before prev month => 2+ months
        top_lost = sp[lost].sort_values(ascending=False).head(5)
        out["customers"] = {
            "prev_n": int(len(sp)), "cur_n": int(len(sc)),
            "lost_n": int(len(lost)), "lost_spend": float(sp[lost].sum()), "lost_regular_n": int(len(regulars)),
            "new_n": int(len(new)), "new_spend": float(sc[new].sum()),
            "kept_n": int(len(both)), "kept_change": float(sc[both].sum() - sp[both].sum()),
            "noid_change": float(c.loc[c["CustomerID"].isna(), "TotalPrice"].sum()
                                 - p.loc[p["CustomerID"].isna(), "TotalPrice"].sum()),
            "top_lost": [{"id": _cid(i), "spend": float(v)} for i, v in top_lost.items()],
        }

    # ---- products
    if "Product" in d.columns:
        pp, pc = p.groupby("Product")["TotalPrice"].sum(), c.groupby("Product")["TotalPrice"].sum()
        allp = pp.index.union(pc.index)
        t = pd.DataFrame({"prev": pp.reindex(allp).fillna(0.0), "cur": pc.reindex(allp).fillna(0.0)})
        t["change"] = t["cur"] - t["prev"]
        down = t[t["change"] < 0].sort_values("change").head(5)
        up = t[t["change"] > 0].sort_values("change", ascending=False).head(5)
        row = lambda n, r: {"name": str(n), "prev": float(r["prev"]), "cur": float(r["cur"]), "change": float(r["change"])}
        out["products"] = {
            "down": [row(n, r) for n, r in down.iterrows()],
            "up": [row(n, r) for n, r in up.iterrows()],
            "down_top3": float(down.head(3)["change"].sum()), "down_top3_n": int(len(down.head(3))),
            "up_top3": float(up.head(3)["change"].sum()), "up_top3_n": int(len(up.head(3))),
        }
        # ---- stock-outs among the products that fell
        if "Stock" in d.columns:
            # last stock figure recorded up to the end of the month (a product with no sales this month still counts)
            s = pd.to_numeric(d[d["Month"] <= cur].sort_values("InvoiceDate").groupby("Product")["Stock"].last(),
                              errors="coerce")
            falling = t[t["change"] < 0]
            hit = falling[falling.index.map(lambda n: bool(s.get(n, 1) <= 0))].sort_values("change")
            out["stock"] = {"n": int(len(hit)), "loss": float(-hit["change"].sum()),
                            "names": [str(n) for n in hit.head(3).index]}
    return out


def build_actions(df, result):
    """Neutral action items: what, how much money is involved, and a priority."""
    span = max((df["InvoiceDate"].max() - df["InvoiceDate"].min()).days / 30.4375, 1.0)
    month_total = float(df["TotalPrice"].sum()) / span or 1.0
    items = []
    seg = result.get("segmentation")
    if seg:
        by = {s["Segment"]: s for s in seg["segments"]}
        for name, rate in WIN_BACK_RATES.items():
            s = by.get(name)
            if s and s["Customers"] >= 1:
                monthly = float(s["Revenue"]) / span
                items.append({"kind": "winback", "segment": name, "n": int(s["Customers"]),
                              "days": int(round(s["Recency"])), "share": float(s["RevenueShare"]),
                              "monthly": monthly, "rate": int(round(rate * 100)),
                              "gain": monthly * rate, "at_stake": monthly})
        s = by.get("Champions")
        if s:
            monthly = float(s["Revenue"]) / span
            items.append({"kind": "protect", "segment": "Champions", "n": int(s["Customers"]),
                          "share": float(s["RevenueShare"]), "monthly": monthly, "at_stake": monthly})
    prod = result.get("products")
    if prod:
        low = prod.get("low_stock") or []
        if low:
            names = [x["name"] for x in low[:3]]
            monthly = float(df.loc[df["Product"].isin(names), "TotalPrice"].sum()) / span if "Product" in df.columns else 0.0
            items.append({"kind": "reorder", "names": names, "note": low[0]["note"],
                          "monthly": monthly, "at_stake": monthly})
        slow = prod.get("slow") or []
        if slow:
            items.append({"kind": "clear", "name": slow[0]["name"], "why": slow[0]["why"],
                          "idea": slow[0]["idea"], "at_stake": 0.0})
    for it in items:
        share = it["at_stake"] / month_total
        it["priority"] = "High" if share >= 0.10 else "Medium" if share >= 0.03 else "Low"
    rank = {"High": 0, "Medium": 1, "Low": 2}
    items.sort(key=lambda x: (rank[x["priority"]], -x["at_stake"]))
    return items[:5]


# ------------------------------------------------------------------ sentences
def _t(text, lang, **kw):
    s = tr(text, lang)
    try:
        return s.format(**kw)
    except (KeyError, IndexError, ValueError):
        return text.format(**kw)


def _m(x):
    return f"{abs(x):,.0f}"


def _label(period, lang):
    y, m = period.split("-")
    name = MONTHS[int(m) - 1]
    return f"{MONTHS_TA.get(name, name) if lang == 'ta' else name} {y}"


def _pct(x):
    return "-" if x is None else f"{x:+.1f}%"


def _change(a, b):
    return _pct((b - a) / a * 100) if a else "-"


def why_text(w, lang="en"):
    """Turn the numbers from analyse_change into sentences and small tables."""
    if not w:
        return {"ok": False, "message": _t("This file does not have the columns needed to compare months.", lang)}
    if not w.get("ok"):
        r = w.get("reason")
        if r == "short":
            msg = _t("We need at least two full months of sales to explain a change. This file has {n}.", lang, n=w.get("n", 0))
        elif r == "gap":
            msg = _t("There are no sales in the month before {cur}, so there is nothing to compare with.", lang,
                     cur=_label(w["cur"], lang))
        else:
            msg = _t("This file does not have the columns needed to compare months.", lang)
        return {"ok": False, "message": msg}

    cur, prev = _label(w["cur"], lang), _label(w["prev"], lang)
    a, b = _m(w["prev_total"]), _m(w["cur_total"])
    delta, pct = w["delta"], w["pct"]
    tone = "flat" if abs(pct) < FLAT_PCT else ("up" if delta > 0 else "down")
    if tone == "down":
        headline = _t("Sales fell {pct}% from {prev} to {cur}: {a} down to {b}.", lang, pct=f"{abs(pct):.1f}", prev=prev, cur=cur, a=a, b=b)
    elif tone == "up":
        headline = _t("Sales rose {pct}% from {prev} to {cur}: {a} up to {b}.", lang, pct=f"{abs(pct):.1f}", prev=prev, cur=cur, a=a, b=b)
    else:
        headline = _t("Sales stayed about the same from {prev} to {cur}: {a} and {b}.", lang, prev=prev, cur=cur, a=a, b=b)

    # candidate reasons: (size of the effect, sentence). Only those that push the same way as the change.
    s = 1 if delta > 0 else -1
    cand = []

    def add(effect, text):
        if effect * s > 0 and abs(effect) >= MIN_SHARE * abs(delta):
            cand.append((abs(effect), text))

    cu = w.get("customers")
    if cu:
        if s < 0 and cu["lost_n"]:
            txt = _t("{n} customers who bought in {prev} did not buy in {cur}. Together they spent {amt} in {prev}.", lang,
                     n=f"{cu['lost_n']:,}", prev=prev, cur=cur, amt=_m(cu["lost_spend"]))
            if cu["lost_regular_n"]:
                txt += " " + _t("{k} of them had bought in 2 or more earlier months, so they were regular customers.", lang,
                                k=f"{cu['lost_regular_n']:,}")
            add(-cu["lost_spend"], txt)
        if s > 0 and cu["new_n"]:
            add(cu["new_spend"], _t("{n} new customers bought in {cur} and spent {amt}.", lang,
                                    n=f"{cu['new_n']:,}", cur=cur, amt=_m(cu["new_spend"])))
        k = cu["kept_change"]
        add(k, _t("Customers who came back spent {amt} more than in {prev}." if k > 0 else
                  "Customers who came back spent {amt} less than in {prev}.", lang, amt=_m(k), prev=prev))
        nid = cu["noid_change"]
        add(nid, _t("Sales with no customer ID were {amt} higher." if nid > 0 else
                    "Sales with no customer ID were {amt} lower.", lang, amt=_m(nid)))
    else:
        o, bk = w["orders"], w["basket"]
        add(o["effect"], _t("{n} more orders ({a} in {prev}, {b} in {cur}), which is {amt} of sales." if o["effect"] > 0 else
                            "{n} fewer orders ({a} in {prev}, {b} in {cur}), which is {amt} of sales.", lang,
                            n=f"{abs(o['cur'] - o['prev']):,}", a=f"{o['prev']:,}", b=f"{o['cur']:,}", prev=prev, cur=cur,
                            amt=_m(o["effect"])))
        add(bk["effect"], _t("Each order was bigger: {a} on average in {prev}, {b} in {cur}." if bk["effect"] > 0 else
                             "Each order was smaller: {a} on average in {prev}, {b} in {cur}.", lang,
                             a=_m(bk["prev"]), b=_m(bk["cur"]), prev=prev, cur=cur))

    pr = w.get("products")
    if pr:
        if s < 0 and pr["down"]:
            names = ", ".join(x["name"] for x in pr["down"][:3])
            add(pr["down_top3"], _t("The {k} products with the biggest drops ({names}) lost {amt} together.", lang,
                                    k=pr["down_top3_n"], names=names, amt=_m(pr["down_top3"])))
        if s > 0 and pr["up"]:
            names = ", ".join(x["name"] for x in pr["up"][:3])
            add(pr["up_top3"], _t("The {k} products with the biggest gains ({names}) added {amt} together.", lang,
                                  k=pr["up_top3_n"], names=names, amt=_m(pr["up_top3"])))
    st = w.get("stock")
    if st and s < 0 and st["n"]:
        add(-st["loss"], _t("{n} of the falling products had no stock left in your file: {names}.", lang,
                            n=st["n"], names=", ".join(st["names"])))
    dy = w["days"]
    if dy["prev"] and abs(dy["cur"] - dy["prev"]) >= 2:
        add(w["prev_total"] / dy["prev"] * (dy["cur"] - dy["prev"]),
            _t("{cur} had {a} selling days against {b} in {prev}.", lang, cur=cur, a=dy["cur"], b=dy["prev"], prev=prev))

    cand.sort(key=lambda x: -x[0])
    reasons = [t for _, t in cand[:3]]
    if tone == "flat":
        reasons = [_t("Sales were steady, so there is nothing big to explain.", lang)]
    elif not reasons:
        reasons = [_t("No single cause stands out. The change is spread across many customers and products.", lang)]

    # month against month table
    rows = [(tr("Sales", lang), w["prev_total"], w["cur_total"]),
            (tr("Orders", lang), w["orders"]["prev"], w["orders"]["cur"]),
            (tr("Average order", lang), w["basket"]["prev"], w["basket"]["cur"])]
    if cu:
        rows.append((tr("Customers who bought", lang), cu["prev_n"], cu["cur_n"]))
    rows.append((tr("Selling days", lang), dy["prev"], dy["cur"]))
    table = [{"label": l, "prev": f"{p:,.0f}", "cur": f"{c:,.0f}", "change": _change(p, c)} for l, p, c in rows]

    def prod_rows(lst):
        return [{"name": x["name"], "prev": _m(x["prev"]), "cur": _m(x["cur"]),
                 "change": ("+" if x["change"] > 0 else "-") + _m(x["change"])} for x in lst]

    notes = []
    ly = w.get("last_year")
    if ly and abs(ly["pct"]) >= FLAT_PCT:
        notes.append(_t("Compared with {ly} a year earlier, {cur} sales are {pct}% higher." if ly["pct"] > 0 else
                        "Compared with {ly} a year earlier, {cur} sales are {pct}% lower.", lang,
                        ly=_label(ly["month"], lang), cur=cur, pct=f"{abs(ly['pct']):.1f}"))
    if w.get("partial_last"):
        notes.append(_t("{m} is not finished, so it was left out.", lang, m=_label(w["partial_last"], lang)))
    if not cu:
        notes.append(_t("Your file has no customer column, so customers could not be checked.", lang))
    if not w.get("has_stock_col"):
        notes.append(_t("Your file has no stock column, so stock-outs could not be checked.", lang))

    return {"ok": True, "tone": tone, "headline": headline, "reasons": reasons, "table": table,
            "prev_label": prev, "cur_label": cur,
            "down": prod_rows(pr["down"]) if pr else [], "up": prod_rows(pr["up"]) if pr else [],
            "notes": notes}


def actions_text(items, lang="en"):
    out = []
    for it in items or []:
        k = it["kind"]
        if k == "winback":
            seg = tr(it["segment"], lang)
            title = _t("Win back your {segment} customers", lang, segment=seg)
            why = _t("{n} customers (about {share}% of your sales) last bought around {days} days ago.", lang,
                     n=f"{it['n']:,}", share=f"{it['share']:.1f}", days=it["days"])
            impact = _t("They used to bring about {monthly} a month. If {rate}% of them come back, that is about {gain} more a month (estimate).",
                        lang, monthly=_m(it["monthly"]), rate=it["rate"], gain=_m(it["gain"]))
        elif k == "protect":
            title = _t("Look after your {segment}", lang, segment=tr(it["segment"], lang))
            why = _t("{n} customers bring {share}% of your sales.", lang, n=f"{it['n']:,}", share=f"{it['share']:.1f}")
            impact = _t("They bring about {monthly} a month. Losing them would hurt most, so thank them and give them early access to new items.",
                        lang, monthly=_m(it["monthly"]))
        elif k == "reorder":
            title = _t("Reorder now: {names}", lang, names=", ".join(it["names"]))
            why = tr(it["note"], lang)
            impact = _t("These products bring about {monthly} a month in sales that you could lose if they run out.",
                        lang, monthly=_m(it["monthly"]))
        else:
            title = _t("Move slow stock: start with {name}", lang, name=it["name"])
            why = tr(it["why"], lang)
            impact = _t("Not estimated in money. Selling it frees shelf space and cash. Idea: {idea}.", lang,
                        idea=tr(it["idea"], lang))
        out.append({"tone": it["priority"].lower(), "priority": tr(it["priority"] + " priority", lang),
                    "title": title, "why": why, "impact": impact})
    return out
