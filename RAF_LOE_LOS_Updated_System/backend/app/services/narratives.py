def generate_earnings_description(extracted: dict, calculation_type="LOE") -> str:
    pre = extracted.get("pre_morbid_mentions") or []
    post = extracted.get("post_morbid_mentions") or []
    emp = extracted.get("employment_mentions") or []
    edu = extracted.get("education_mentions") or []
    retire = extracted.get("retirement_age") or "the normal retirement age applicable to the scenario"
    return f"""Based on the Industrial Psychologist report and information extracted from the available source documents, the claimant's educational, employment and career progression background was considered for actuarial modelling purposes. The extracted education references include: {'; '.join(edu[:3]) if edu else 'not clearly identified in the uploaded report'}.

The pre-morbid scenario is based on the career and earnings progression described by the Industrial Psychologist. Key extracted pre-morbid references include: {'; '.join(pre[:3]) if pre else 'no direct pre-morbid paragraph was automatically identified'}.

The post-morbid scenario is based on the reported accident-related limitations and residual earning capacity. Key extracted post-morbid references include: {'; '.join(post[:3]) if post else 'no direct post-morbid paragraph was automatically identified'}.

For calculation purposes, earnings are projected to retirement age {retire}, subject to the actuarial assumptions, contingencies, inflationary increases, taxation treatment, RAF cap application where applicable, and the final scenario selections made by the actuary."""

def actuarial_opinion(report_type: str, total: float) -> str:
    return f"The calculated net {report_type} amount, based on the selected assumptions and contingencies, is {total:,.2f}. This figure is subject to final actuarial review and validation against the applicable medico-legal evidence."
