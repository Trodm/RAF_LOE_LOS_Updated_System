def present_value_annuity(amount, years, escalation=0.06, discount=0.045):
    total = 0.0
    for y in range(1, int(years) + 1):
        total += amount * ((1 + escalation) ** y) / ((1 + discount) ** y)
    remainder = years - int(years)
    if remainder > 0:
        y = int(years) + 1
        total += remainder * amount * ((1 + escalation) ** y) / ((1 + discount) ** y)
    return round(total, 2)

def calculate_loe(data):
    pre = float(data.pre_morbid_annual_income)
    post = float(data.post_morbid_annual_income)
    diff = max(pre - post, 0)
    past_gross = diff * float(data.past_years)
    future_gross = present_value_annuity(diff, float(data.future_years), float(data.annual_escalation), float(data.discount_rate))
    past_net = past_gross * (1 - float(data.past_contingency))
    future_net = future_gross * (1 - float(data.future_contingency))
    return {
        "past_gross_loss": round(past_gross, 2),
        "future_gross_loss": round(future_gross, 2),
        "past_net_loss": round(past_net, 2),
        "future_net_loss": round(future_net, 2),
        "total_net_loss": round(past_net + future_net, 2),
        "method_note": "Simplified first-version LOE engine. Replace/extend with validated actuarial formulas, RAF cap, tax tables, mortality, and firm-specific Excel model logic."
    }

def calculate_los(data):
    results = []
    household_income = float(data.deceased_annual_income) + float(data.spouse_income)
    base_support = float(data.deceased_annual_income)
    total = 0.0
    for b in data.beneficiaries:
        past = base_support * float(b.support_share) * float(data.past_years)
        future = present_value_annuity(base_support * float(b.support_share), float(b.dependency_years), float(data.future_escalation), float(data.discount_rate))
        net = (past + future) * (1 - float(data.contingency))
        row = {"beneficiary": b.name, "relationship": b.relationship, "past_support_loss": round(past,2), "future_support_loss": round(future,2), "net_loss": round(net,2)}
        results.append(row); total += net
    return {"beneficiaries": results, "household_income": round(household_income,2), "total_net_loss": round(total,2), "method_note": "Simplified first-version LOS engine. Extend with mortality, remarriage, support redistribution, tax, cap and firm-specific models."}
