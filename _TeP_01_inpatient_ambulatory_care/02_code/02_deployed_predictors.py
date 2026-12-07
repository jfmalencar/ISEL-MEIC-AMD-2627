# ----------------------------------------------------------------------
# Jessé Alencar - A51745
# Rafael Santos - A54977
# mLDm | TeP_01
# v01
# ----------------------------------------------------------------------
"""
Standalone prediction application (TeP_01, handout section 5.2).

Loads the persisted final models (03_output/sns_deployed_models.joblib),
validates the new observations (01_input/_mLDm_00_sns_data_C.csv), applies
the required feature transformations and predicts the three targets:

    inpatient_level, num_inpatient_day, has_death

The predictions are saved to 03_output/_mLDm_00_sns_data_C_prediction.csv,
preserving the five input attributes (unchanged, in their original column
order), with exactly one output record per input record, in the original order.

No model is trained here: the persisted pipelines are only used to predict.

Usage (from any folder):
    python 02_deployed_predictors.py
    python 02_deployed_predictors.py <input_csv> <output_csv>

Requires sns_models.py in the same folder as this script (the persisted
pipelines reference its classes).
"""

import argparse
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE = BASE_DIR.parent

DEFAULT_MODELS = WORKSPACE / "03_output" / "sns_deployed_models.joblib"
DEFAULT_INPUT = WORKSPACE / "01_input" / "_mLDm_00_sns_data_C.csv"
DEFAULT_OUTPUT = WORKSPACE / "03_output" / "_mLDm_00_sns_data_C_prediction.csv"

# the persisted pipelines reference classes defined in sns_models.py
sys.path.insert(0, str(BASE_DIR))

UNKNOWN_INSTITUTION_ID = -1  # never seen in training -> handled as unseen category


class InputValidationError(Exception):
    """The input file cannot be used to produce valid predictions."""


# ----------------------------------------------------------------------
# input validation
# ----------------------------------------------------------------------
def read_input(path, input_columns):
    """Read the input CSV as text, so the original values are preserved."""
    if not path.is_file():
        raise InputValidationError(f"input file not found: {path}")

    data = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")

    missing = [c for c in input_columns if c not in data.columns]
    if missing:
        raise InputValidationError(f"missing input columns: {missing} (found: {list(data.columns)})")

    extra = [c for c in data.columns if c not in input_columns]
    if extra:
        print(f"[warning] ignoring additional input columns: {extra}")

    if data.empty:
        raise InputValidationError("input file has no observations")

    # keep the five attributes in the order presented in the input file
    ordered = [c for c in data.columns if c in input_columns]
    return data[ordered]


def validate_structure(data):
    """Structural validation: values that make prediction impossible."""
    errors = []

    for column in data.columns:
        empty = (data[column].str.strip() == "").sum()
        if column in ("period", "diagnosis") and empty:
            errors.append(f"{column}: {empty} empty values")

    period = pd.to_datetime(data["period"].str.strip(), format="%Y-%m", errors="coerce")
    invalid_period = period.isna() & (data["period"].str.strip() != "")
    if invalid_period.any():
        examples = data.loc[invalid_period, "period"].unique()[:5].tolist()
        errors.append(f"period: {invalid_period.sum()} values not in YYYY-MM format, e.g. {examples}")

    diagnosis = pd.to_numeric(data["diagnosis"].str.strip(), errors="coerce")
    invalid_diagnosis = (diagnosis.isna() | (diagnosis % 1 != 0)) & (data["diagnosis"].str.strip() != "")
    if invalid_diagnosis.any():
        examples = data.loc[invalid_diagnosis, "diagnosis"].unique()[:5].tolist()
        errors.append(f"diagnosis: {invalid_diagnosis.sum()} non-integer codes, e.g. {examples}")

    if errors:
        raise InputValidationError("invalid input:\n  - " + "\n  - ".join(errors))

    return period, diagnosis.astype("int64")


# ----------------------------------------------------------------------
# feature transformation
# ----------------------------------------------------------------------
def build_model_input(data, period, diagnosis, bundle):
    """
    Transform the input attributes into the observation-unit attributes used
    in training: (period, id_institution, id_diagnosis, age_group, sex).
    The remaining feature construction is part of each persisted pipeline.
    """
    institution_ids = bundle["institution_ids"]
    name_corrections = bundle["name_corrections"]

    names = data["institution"].str.strip()
    names = names.map(lambda n: name_corrections.get(n, n))     # same corrections as integration
    id_institution = names.map(institution_ids).fillna(UNKNOWN_INSTITUTION_ID).astype("int64")

    return pd.DataFrame({
        "period": period,
        "id_institution": id_institution,
        "id_diagnosis": diagnosis,
        "age_group": data["age_group"].str.strip(),
        "sex": data["sex"].str.strip(),
    }, index=data.index), names


def report_unseen_values(model_input, names, bundle):
    """Count values never observed in training (handled by the models)."""
    known = bundle["known_values"]
    observed = {
        "institution": names,
        "diagnosis": model_input["id_diagnosis"],
        "age_group": model_input["age_group"],
        "sex": model_input["sex"],
    }
    print("previously unseen values (predicted with the training fallback):")
    unseen = {}
    for attribute, values in observed.items():
        mask = ~values.isin(known[attribute])
        unseen[attribute] = mask
        examples = sorted(set(values[mask].astype(str)))[:5]
        print(f"  {attribute:11}: {int(mask.sum()):6} records" + (f" | values: {examples}" if examples else ""))
    return unseen


# ----------------------------------------------------------------------
# prediction
# ----------------------------------------------------------------------
def predict(model_input, bundle):
    predictions = {}
    for target in bundle["output_targets"]:
        y = bundle["models"][target].predict(model_input)
        if target == "num_inpatient_day":
            # number of inpatient days: non-negative integer count
            y = np.clip(np.rint(y), 0, None).astype("int64")
        elif target == "has_death":
            y = y.astype("int64")
        predictions[target] = y
    return pd.DataFrame(predictions, index=model_input.index)


def main():
    parser = argparse.ArgumentParser(description="TeP_01 standalone predictor")
    parser.add_argument("input_csv", nargs="?", default=DEFAULT_INPUT, type=Path)
    parser.add_argument("output_csv", nargs="?", default=DEFAULT_OUTPUT, type=Path)
    parser.add_argument("--models", default=DEFAULT_MODELS, type=Path)
    args = parser.parse_args()

    # 1. load the persisted models and preprocessing components (no retraining)
    bundle = joblib.load(args.models)
    meta = bundle["metadata"]
    print(f"models loaded: {args.models.name} | trained on {meta['trained_on']} "
          f"({meta['n_observations']} observations) | no training performed")
    for s in meta["selected"]:
        print(f"  {s['problem']:18} -> {s['candidate']}")

    # 2. read and validate the input
    data = read_input(args.input_csv, bundle["input_columns"])
    period, diagnosis = validate_structure(data)
    print(f"input: {args.input_csv.name} | {len(data)} observations | "
          f"periods {period.min():%Y-%m} .. {period.max():%Y-%m}")

    # 3. feature transformation and unseen-value report
    model_input, names = build_model_input(data, period, diagnosis, bundle)
    report_unseen_values(model_input, names, bundle)

    # 4. predict the three targets
    predictions = predict(model_input, bundle)

    # 5. output: original attributes (unchanged) + targets, same order and size
    output = pd.concat([data, predictions], axis=1)
    assert len(output) == len(data), "output must have one record per input record"
    assert output[data.columns].equals(data), "input attributes must be preserved"
    assert list(output.columns[-3:]) == ["inpatient_level", "num_inpatient_day", "has_death"]

    args.output_csv.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(args.output_csv, index=False, encoding="utf-8")

    print(f"predictions saved: {args.output_csv} ({len(output)} records)")
    print(f"  has_death       : {predictions['has_death'].value_counts().sort_index().to_dict()}")
    print(f"  inpatient_level : {predictions['inpatient_level'].value_counts().to_dict()}")
    print(f"  num_inpatient_day: mean {predictions['num_inpatient_day'].mean():.1f} | "
          f"median {predictions['num_inpatient_day'].median():.0f} | max {predictions['num_inpatient_day'].max()}")


if __name__ == "__main__":
    try:
        main()
    except InputValidationError as error:
        print(f"[error] {error}", file=sys.stderr)
        sys.exit(1)
