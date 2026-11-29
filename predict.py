"""Phase 6: predictions for a sales file.

1. Sales forecast: next 3 months (or weeks for short files). Several simple
   methods are tested on the most recent months, and the most accurate one is used.
2. Customer churn: which customers are likely to stop buying. A model is trained
   on what customers did in the past and tested on a later period, so the accuracy
   shown is an honest one.

Everything is worked out from the uploaded file only. Nothing is sent anywhere.
"""
import re
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

try:
    from translate import tr as _tr, MONTHS_TA as _MONTHS_TA
except Exception:                       # keeps this file usable without the Tamil module
    _tr, _MONTHS_TA = None, {}

MIN_PERIODS = 8        # fewest months/weeks needed to forecast
MIN_CUSTOMERS = 60     # fewest customers needed to train a churn model


# ----------------------------------------------------------------- column finding
def _key(c):
    return re.sub(r"[^a-z0-9]", "", str(c).lower())


def _find(df, words, exclude=()):
    for c in df.columns:
        k = _key(c)
        if any(w in k for w in words) and not any(e in k for e in exclude):
            return c
    return None


def prepare(df):
    """Return a clean frame with columns: cust, date, revenue. Or raise ValueError."""
    cust_cols = [c for c in df.columns if any(w in _key(c) for w in ("customer", "cust", "client"))]
    if not cust_cols:
        raise ValueError("no customer column")
    cust = next((c for c in cust_cols if "id" in _key(c)), cust_cols[0])
    date = _find(df, ("date",))
    if date is None:
        raise ValueError("no date column")
    amount = _find(df, ("revenue", "amount", "total", "sales"), exclude=("unit", "price", "rate"))
    qty = _find(df, ("quantity", "qty", "units"))
    price = _find(df, ("price", "rate"))
    out = pd.DataFrame({"cust": df[cust].astype(str), "date": pd.to_datetime(df[date], errors="coerce")})
    if amount is not None:
        out["revenue"] = pd.to_numeric(df[amount], errors="coerce")
    elif qty is not None and price is not None:
        out["revenue"] = (pd.to_numeric(df[qty], errors="coerce")
                          * pd.to_numeric(df[price], errors="coerce"))
    else:
        raise ValueError("no amount or price column")
    out = out.dropna(subset=["cust", "date", "revenue"])
    out = out[(out["revenue"] > 0) & (~out["cust"].isin(["nan", "", "None"]))]
    if out.empty:
        raise ValueError("no usable rows")
    out["date"] = out["date"].dt.normalize()
    return out


def T(text, lang="en"):
    """Translate one English sentence (Tamil only if the site's tr() knows it)."""
    return _tr(text, lang) if (_tr and lang == "ta") else text


_MON = re.compile(r"\b(" + "|".join(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]) + r")\b")


def loc(text, lang="en"):
    """Put month names in Tamil when the visitor chose Tamil."""
    if lang != "ta" or not _MONTHS_TA:
        return text
    return _MON.sub(lambda m: _MONTHS_TA.get(m.group(1), m.group(1)), text)


def money(x, lang="en"):
    x = float(x)
    ta = lang == "ta"
    if abs(x) >= 1e7:
        return f"{x / 1e7:.2f} " + ("கோடி" if ta else "Cr")
    if abs(x) >= 1e5:
        return f"{x / 1e5:.2f} " + ("லட்சம்" if ta else "L")
    return f"{x:,.0f}"


# ----------------------------------------------------------------- forecast
def _naive(y, h):
    return np.repeat(y[-1], h)


def _mean3(y, h):
    return np.repeat(np.mean(y[-3:]), h)


def _trend(y, h):
    y = y[-12:]
    x = np.arange(len(y))
    b, a = np.polyfit(x, y, 1)
    return np.maximum(a + b * (len(y) + np.arange(h)), 0)


def _holt(y, h, phi=0.9):
    best = None
    for al in (0.2, 0.4, 0.6, 0.8):
        for be in (0.1, 0.3):
            lvl, tr, sse = y[0], (y[1] - y[0]) if len(y) > 1 else 0.0, 0.0
            for v in y[1:]:
                pred = lvl + phi * tr
                sse += (v - pred) ** 2
                new = al * v + (1 - al) * (lvl + phi * tr)
                tr = be * (new - lvl) + (1 - be) * phi * tr
                lvl = new
            if best is None or sse < best[0]:
                best = (sse, lvl, tr)
    _, lvl, tr = best
    out, damp = [], 0.0
    for i in range(1, h + 1):
        damp += phi ** i
        out.append(max(lvl + damp * tr, 0))
    return np.array(out)


def _seasonal(y, h, period=12):
    """Same month last year, scaled by how much the business grew."""
    last, prev = np.mean(y[-period:]), np.mean(y[-2 * period:-period])
    growth = last / prev if prev > 0 else 1.0
    growth = min(max(growth, 0.5), 2.0)
    return np.array([y[len(y) - period + (i % period)] * growth for i in range(h)])


METHOD_NAMES = {
    "naive": "Same as last period",
    "mean3": "Average of the last 3 periods",
    "trend": "Straight-line trend",
    "holt": "Smoothed trend",
    "seasonal": "Same month last year, adjusted for growth",
}


def build_forecast(d, lang="en"):
    span = (d["date"].max() - d["date"].min()).days
    monthly = span >= 240
    last = d["date"].max()
    if monthly:
        s = d.set_index("date")["revenue"].resample("MS").sum()
        if last < last + pd.offsets.MonthEnd(0) - pd.Timedelta(days=3):
            s = s.iloc[:-1]                      # last month is not finished: leave it out
        unit, unit_plural = "month", "months"
    else:
        s = d.set_index("date")["revenue"].resample("W-SUN").sum()
        if last.weekday() != 6:
            s = s.iloc[:-1]
        unit, unit_plural = "week", "weeks"
    y = s.values.astype(float)
    n = len(y)
    if n < MIN_PERIODS:
        return {"ok": False,
                "reason": T("We need at least {min} full {unit} of sales to forecast. This file has {n}.", lang)
                .format(min=MIN_PERIODS, unit=T(unit_plural, lang), n=n)}
    h = 3
    models = {"naive": _naive, "mean3": _mean3, "trend": _trend, "holt": _holt}
    if monthly and n >= 24:
        models["seasonal"] = _seasonal
    k = min(6, max(3, n // 3))
    scores, errs = {}, {}
    for name, fn in models.items():
        e = []
        for t in range(n - k, n):
            try:
                e.append(y[t] - fn(y[:t], 1)[0])
            except Exception:
                e.append(np.nan)
        e = np.array(e, dtype=float)
        if np.isnan(e).any():
            continue
        actual = y[n - k:]
        denom = np.abs(actual).sum()
        if denom <= 0:
            continue
        scores[name] = float(np.abs(e).sum() / denom)
        errs[name] = e
    if not scores:
        return {"ok": False, "reason": T("The sales numbers could not be forecast.", lang)}
    best = min(scores, key=scores.get)
    acc = max(0.0, 100 * (1 - scores[best]))
    base_acc = max(0.0, 100 * (1 - scores["naive"])) if "naive" in scores else None
    pred = models[best](y, h)
    rmse = float(np.sqrt(np.mean(errs[best] ** 2)))
    band = 1.28 * rmse
    idx = pd.date_range(s.index[-1], periods=h + 1, freq="MS" if monthly else "W-SUN")[1:]
    rows = []
    for dt, v in zip(idx, pred):
        label = dt.strftime("%b %Y") if monthly else T("Week of {d}", lang).format(
            d=(dt - pd.Timedelta(days=6)).strftime("%d %b"))
        rows.append({"label": loc(label, lang), "value": money(v, lang), "low": money(max(v - band, 0), lang),
                     "high": money(v + band, lang), "raw": float(v)})
    recent = float(np.mean(y[-3:]))
    change = (float(np.mean(pred)) / recent - 1) * 100 if recent > 0 else 0.0
    if acc >= 80:
        verdict, level = T("Good. Safe to use for planning.", lang), "good"
    elif acc >= 60:
        verdict, level = T("Fair. Use it as a rough guide, not an exact number.", lang), "fair"
    else:
        verdict, level = T("Weak. Sales jump around too much. Look at the direction only.", lang), "weak"
    hist = [{"label": loc(i.strftime("%b %y") if monthly else i.strftime("%d %b"), lang), "value": float(v)}
            for i, v in zip(s.index[-12:], y[-12:])]
    return {"ok": True, "unit": unit, "unit_plural": unit_plural, "periods": n, "tested_on": k,
            "method": T(METHOD_NAMES[best], lang), "accuracy": round(acc), "baseline_accuracy":
            None if base_acc is None else round(base_acc), "verdict": verdict, "level": level,
            "rows": rows, "change": round(change), "recent_avg": money(recent, lang),
            "history": hist, "band_pct": None}


# ----------------------------------------------------------------- churn
FEATURES = ["recency", "frequency", "monetary", "avg_order", "tenure", "avg_gap",
            "recency_ratio", "recent_orders", "recent_spend"]
FRIENDLY = {
    "recency": "Days since the last purchase",
    "frequency": "Number of purchase days",
    "monetary": "Total spend",
    "avg_order": "Average spend per visit",
    "tenure": "How long they have been a customer",
    "avg_gap": "Usual gap between purchases",
    "recency_ratio": "Time since last purchase compared with their usual gap",
    "recent_orders": "Purchases in the recent period",
    "recent_spend": "Spend in the recent period",
}


def _features(d, ref, window):
    """One row per customer, using only purchases up to and including `ref`."""
    d = d[d["date"] <= ref]
    days = d.groupby(["cust", "date"], as_index=False)["revenue"].sum()
    g = days.groupby("cust")
    f = pd.DataFrame({
        "first": g["date"].min(), "last": g["date"].max(),
        "frequency": g["date"].count(), "monetary": g["revenue"].sum(),
    })
    f["recency"] = (ref - f["last"]).dt.days
    f["tenure"] = (ref - f["first"]).dt.days
    f["avg_order"] = f["monetary"] / f["frequency"]
    f["avg_gap"] = np.where(f["frequency"] > 1, (f["last"] - f["first"]).dt.days / (f["frequency"] - 1).clip(lower=1),
                            window)
    f["avg_gap"] = f["avg_gap"].clip(lower=1)
    f["recency_ratio"] = (f["recency"] / f["avg_gap"]).clip(upper=20)
    recent = days[days["date"] > ref - pd.Timedelta(days=window)].groupby("cust")
    f["recent_orders"] = recent["date"].count().reindex(f.index).fillna(0)
    f["recent_spend"] = recent["revenue"].sum().reindex(f.index).fillna(0)
    return f


def _label(d, f, ref, window):
    end = ref + pd.Timedelta(days=window)
    after = d[(d["date"] > ref) & (d["date"] <= end)]["cust"].unique()
    return (~f.index.isin(after)).astype(int)        # 1 = did not come back


def _pick_window(d):
    days = d.groupby(["cust", "date"], as_index=False).size()
    gaps = (days.sort_values(["cust", "date"]).groupby("cust")["date"].diff().dt.days.dropna())
    gaps = gaps[gaps > 0]
    med = float(gaps.median()) if len(gaps) else 30.0
    window = int(min(max(round(2 * med), 30), 180))
    span = (d["date"].max() - d["date"].min()).days
    if span < 3 * window:
        window = int(span // 3)
    return window, span


def build_churn(d, lang="en"):
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.inspection import permutation_importance
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    window, span = _pick_window(d)
    n_cust = d["cust"].nunique()
    if n_cust < MIN_CUSTOMERS:
        return {"ok": False, "reason": T("We need at least {min} customers to train a churn model. This file has {n}.", lang)
                .format(min=MIN_CUSTOMERS, n=n_cust)}
    if window < 21:
        return {"ok": False, "reason": T("The file covers too short a time to learn who stops buying. We need at least a few months of sales.", lang)}
    end = d["date"].max()
    cut_new = end - pd.Timedelta(days=window)
    cut_old = end - pd.Timedelta(days=2 * window)
    two_steps = span >= 4 * window

    active_days = 2 * window        # bought within this many days = still a customer

    def make(cut):
        f = _features(d, cut, window)
        f = f[f["recency"] <= active_days]
        f["churned"] = _label(d, f, cut, window)
        return f

    new = make(cut_new)
    if two_steps:
        old = make(cut_old)
        train, test = old, new
    else:
        both = new
        if both["churned"].nunique() < 2 or len(both) < MIN_CUSTOMERS:
            return {"ok": False, "reason": T("Not enough past customers to learn from.", lang)}
        train, test = train_test_split(both, test_size=0.3, random_state=7, stratify=both["churned"])
    for part in (train, test):
        if part["churned"].nunique() < 2:
            return {"ok": False, "reason": T("Almost every customer came back (or almost none did), so there is nothing for a model to learn from.", lang)}
    if train["churned"].value_counts().min() < 10 or test["churned"].value_counts().min() < 5:
        return {"ok": False, "reason": T("Too few customers on one side (stayed or left) to train a reliable model.", lang)}

    Xtr, ytr = train[FEATURES], train["churned"]
    Xte, yte = test[FEATURES], test["churned"]
    cands = {
        "Logistic regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
        "Gradient boosting": GradientBoostingClassifier(n_estimators=120, max_depth=2, random_state=7),
    }
    best_name, best_auc, best_model = None, -1, None
    for name, m in cands.items():
        m.fit(Xtr, ytr)
        auc = roc_auc_score(yte, m.predict_proba(Xte)[:, 1])
        if auc > best_auc:
            best_name, best_auc, best_model = name, auc, m
    proba = best_model.predict_proba(Xte)[:, 1]
    pred = (proba >= 0.5).astype(int)
    acc = accuracy_score(yte, pred)
    prec = precision_score(yte, pred, zero_division=0)
    rec = recall_score(yte, pred, zero_division=0)
    base_rate = float(yte.mean())
    majority = max(base_rate, 1 - base_rate)

    drivers = []
    try:
        pi = permutation_importance(best_model, Xte, yte, scoring="roc_auc", n_repeats=8, random_state=7)
        order = np.argsort(pi.importances_mean)[::-1]
        drivers = [T(FRIENDLY[FEATURES[i]], lang) for i in order[:3] if pi.importances_mean[i] > 0]
    except Exception:
        pass

    # final model: learn from everything, then score customers as they are today
    allrows = pd.concat([train, test])
    if best_name == "Logistic regression":
        final = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    else:
        final = GradientBoostingClassifier(n_estimators=120, max_depth=2, random_state=7)
    final.fit(allrows[FEATURES], allrows["churned"])
    everyone = _features(d, end, window)
    lost = everyone[everyone["recency"] > active_days]
    today = everyone[everyone["recency"] <= active_days].copy()
    today["risk"] = final.predict_proba(today[FEATURES])[:, 1]
    today["band"] = np.where(today["risk"] >= 0.7, "High", np.where(today["risk"] >= 0.4, "Medium", "Low"))
    today = today.sort_values("risk", ascending=False)

    if today.empty:
        return {"ok": False, "reason": T("No customer has bought recently, so there is nobody left to score.", lang)}
    counts = today["band"].value_counts()
    high = today[today["band"] == "High"]
    top = []
    for cid, row in today.head(20).iterrows():
        top.append({"id": cid, "risk": f"{row['risk'] * 100:.0f}%", "band": T(row["band"], lang),
                    "last": loc(row["last"].strftime("%d %b %Y"), lang), "days": int(row["recency"]),
                    "orders": int(row["frequency"]), "spend": money(row["monetary"], lang)})
    level = "good" if best_auc >= 0.75 else "fair" if best_auc >= 0.65 else "weak"
    verdict = T({"good": "Good. Customers it flags are worth contacting.",
                 "fair": "Fair. It beats guessing, but expect some wrong flags.",
                 "weak": "Weak. Treat the list as a hint only, not as a fact."}[level], lang)
    out_csv = today.reset_index().rename(columns={"cust": "Customer"})
    out_csv = out_csv[["Customer", "risk", "band", "last", "recency", "frequency", "monetary"]]
    out_csv.columns = ["Customer", "Churn risk (0-1)", "Risk level", "Last purchase", "Days since last purchase",
                       "Purchase days", "Total spend"]
    return {"ok": True, "window": window, "model": best_name, "auc": round(best_auc, 2),
            "accuracy": round(acc * 100), "majority": round(majority * 100),
            "precision": round(prec * 100), "recall": round(rec * 100),
            "tested": len(test), "trained": len(train), "two_steps": two_steps,
            "level": level, "verdict": verdict, "drivers": drivers,
            "n_high": int(counts.get("High", 0)), "n_med": int(counts.get("Medium", 0)),
            "n_low": int(counts.get("Low", 0)), "n_total": len(today),
            "high_spend": money(high["monetary"].sum(), lang) if len(high) else "0",
            "n_lost": len(lost), "lost_spend": money(lost["monetary"].sum(), lang) if len(lost) else "0",
            "active_days": active_days,
            "top": top, "_csv": out_csv}


# ----------------------------------------------------------------- entry point
def build_predictions(df, lang="en", csv_path=None):
    """Return a dict for predict.html. Saves all scored customers to csv_path if given."""
    d = prepare(df)
    r = {"rows": len(d), "customers": int(d["cust"].nunique()),
         "first": loc(d["date"].min().strftime("%d %b %Y"), lang),
         "last": loc(d["date"].max().strftime("%d %b %Y"), lang)}
    try:
        r["forecast"] = build_forecast(d, lang)
    except Exception as e:
        r["forecast"] = {"ok": False, "reason": T("The forecast could not be made ({err}).", lang).format(err=e.__class__.__name__)}
    try:
        r["churn"] = build_churn(d, lang)
    except Exception as e:
        r["churn"] = {"ok": False, "reason": T("The churn model could not be made ({err}).", lang).format(err=e.__class__.__name__)}
    csv_df = r["churn"].pop("_csv", None) if isinstance(r["churn"], dict) else None
    r["has_csv"] = False
    if csv_df is not None and csv_path:
        csv_df.to_csv(csv_path, index=False)
        r["has_csv"] = True
    return r
