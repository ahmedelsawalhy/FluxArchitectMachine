"""L09 Inputs come from earlier steps: in the S3 step order, every decision input that is another decision ID is an entry
record, in an earlier row, or earlier in the same row.

The step-order rule in `spec/s3-flow.md` also asks the check to fail on a skill absent from the vocabulary and on a decision
placed in no row, in two rows, or in a row and the outside list; those are reported here too, because the order means
nothing while the placement is wrong."""
from __future__ import annotations

from . import Result
from ..catalogue import CATALOGUE_REL, ParseError, load_catalogue
from ..findings import Finding, ERROR
from ..s3flow import S3FLOW_REL, load_s3flow

ID = "L09"
RELEASE_ONLY = False


def check(ctx) -> Result:
    res = Result()
    try:
        catalogue = load_catalogue(ctx.root)
    except ParseError as exc:
        res.findings.append(Finding(ID, CATALOGUE_REL, exc.line, ERROR, f"the decision catalogue cannot be read: {exc}"))
        return res
    try:
        flow = load_s3flow(ctx.root)
    except ParseError as exc:
        res.findings.append(Finding(ID, S3FLOW_REL, exc.line, ERROR, f"the S3 flow cannot be read: {exc}"))
        return res

    # Placement: every decision in exactly one of a row, the entry records or the outside list.
    skills = {s["id"] for s in ctx.vocab.get("skills", [])}
    for step in flow.steps:
        for g in step.groups:
            if skills and g.skill not in skills:
                res.findings.append(Finding(ID, S3FLOW_REL, step.line, ERROR, f"step {step.label} names skill {g.skill}, which is not in the vocabulary"))
            for d in g.decisions:
                if d not in catalogue.decisions:
                    res.findings.append(Finding(ID, S3FLOW_REL, step.line, ERROR, f"step {step.label} lists {d}, which is not in the decision catalogue"))
                elif catalogue.decisions[d].skill != g.skill:
                    res.findings.append(Finding(ID, S3FLOW_REL, step.line, ERROR, f"step {step.label} lists {d} under {g.skill}, but {catalogue.decisions[d].skill} owns it"))
    for skill in flow.outside_skills:
        if skills and skill not in skills:
            res.findings.append(Finding(ID, S3FLOW_REL, 0, ERROR, f"the outside list names skill {skill}, which is not in the vocabulary"))
    for did, places in flow.placements(catalogue).items():
        if did not in catalogue.decisions:
            continue
        line = catalogue.decisions[did].line
        if not places:
            res.findings.append(Finding(ID, CATALOGUE_REL, line, ERROR, f"{did} is in no S3 row, is not an entry record and is not on the outside list"))
        elif len(places) > 1:
            res.findings.append(Finding(ID, CATALOGUE_REL, line, ERROR, f"{did} is placed more than once in the S3 flow ({', '.join(places)})"))

    # Order: each input of a placed decision is an entry record, or earlier.
    for d in catalogue.decisions.values():
        res.checked += 1
        pos = flow.position(d.id)
        if pos is None:
            continue                    # entry, outside or unplaced: no order to test
        for dep in d.key_inputs:
            dep_pos = flow.position(dep)
            if dep == d.id:
                why = "reads itself"
            elif flow.is_entry(dep) or (dep_pos is not None and dep_pos < pos):
                continue
            elif dep not in catalogue.decisions:
                why = f"reads {dep}, which is not in the decision catalogue"
            elif dep_pos is None:
                why = f"reads {dep}, which is in no S3 step and is not an entry record"
            else:
                where = "in the same step" if dep_pos[0] == pos[0] else f"in step {flow.steps[dep_pos[0]].label}"
                why = f"reads {dep}, which comes later, {where}"
            res.findings.append(Finding(ID, CATALOGUE_REL, d.line, ERROR, f"{d.id} {why}"))
    return res
