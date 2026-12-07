# ----------------------------------------------------------------------
# Jessé Alencar - A51745
# Rafael Santos - A54977
# mLDm | TeP_01
# v01
# ----------------------------------------------------------------------
"""
Shared modelling components for TeP_01.

This module is imported by:
  - 02_sns_modelling_and_evaluation.ipynb (experimental evaluation)
  - the final-model training code and 02_deployed_predictors.py

Keeping these classes in an importable module (instead of a notebook
cell) is required so that the persisted joblib file can be loaded by
the standalone prediction application.

Components:
  - ObservationUnitFeatures : stateless feature construction from the
                              five observation-unit attributes
  - OneRClassifier          : One-Rule classifier based on DuckDB PIVOT
                              contingency matrices
  - build_pipeline          : reproducible construction of every
                              candidate model (representation + learner)
"""

import duckdb
import numpy as np
import pandas as pd

from sklearn.base import BaseEstimator, ClassifierMixin, TransformerMixin, clone
from sklearn.model_selection import KFold
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler, TargetEncoder
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

RANDOM_STATE = 42

# the five observation-unit attributes (the only allowed raw inputs)
OBSERVATION_UNIT = ["period", "id_institution", "id_diagnosis", "age_group", "sex"]

# categorical features available to the 1R classifier
ONER_FEATURES = ["id_institution", "id_diagnosis", "age_group", "sex", "month"]


# ----------------------------------------------------------------------
# feature construction
# ----------------------------------------------------------------------
class ObservationUnitFeatures(TransformerMixin, BaseEstimator):
    """
    Derive modelling features exclusively from the five observation-unit
    attributes (period, id_institution, id_diagnosis, age_group, sex).

    The transformation is stateless (nothing is learned in `fit`), so it
    cannot leak information between training and testing partitions.
    Hospital activity values of the predicted month are never used.

    Derived columns:
      month, month_sin, month_cos  : seasonality (calendar month)
      year                         : long-term trend
      unit_key                     : institution|diagnosis|age_group|sex
                                     (the monthly series of the unit)
      inst_diag                    : institution|diagnosis
    """

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        X = pd.DataFrame(X)
        period = pd.to_datetime(X["period"])

        out = pd.DataFrame(index=X.index)
        out["id_institution"] = X["id_institution"].astype("int64")
        out["id_diagnosis"] = X["id_diagnosis"].astype("int64")
        out["age_group"] = X["age_group"].astype(str)
        out["sex"] = X["sex"].astype(str)

        out["month"] = period.dt.month.astype("int64")
        out["year"] = period.dt.year.astype("int64")
        out["month_sin"] = np.sin(2 * np.pi * (out["month"] - 1) / 12)
        out["month_cos"] = np.cos(2 * np.pi * (out["month"] - 1) / 12)

        out["inst_diag"] = out["id_institution"].astype(str) + "|" + out["id_diagnosis"].astype(str)
        out["unit_key"] = out["inst_diag"] + "|" + out["age_group"] + "|" + out["sex"]
        return out


# ----------------------------------------------------------------------
# feature representations
# ----------------------------------------------------------------------
REPRESENTATIONS = {
    # R1 | all observation-unit attributes as categorical (one-hot), month as category
    "R1_onehot": "one-hot: institution, diagnosis, age_group, sex, month",
    # R2 | one-hot attributes + cyclic month + numeric year trend
    "R2_cyclic": "one-hot: institution, diagnosis, age_group, sex | numeric: month_sin, month_cos, year",
    # R3 | historical target encoding of the unit series (fitted on training data only)
    "R3_target_enc": "target-encoded: unit_key, inst_diag | one-hot: age_group, sex | numeric: month_sin, month_cos",
}


def make_representation(name, task="classification"):
    """Return the ColumnTransformer for a feature representation."""

    def ohe():
        return OneHotEncoder(handle_unknown="ignore", sparse_output=True)

    if name == "R1_onehot":
        return ColumnTransformer(
            [("cat", ohe(), ["id_institution", "id_diagnosis", "age_group", "sex", "month"])],
            sparse_threshold=1.0,
        )

    if name == "R2_cyclic":
        return ColumnTransformer(
            [
                ("cat", ohe(), ["id_institution", "id_diagnosis", "age_group", "sex"]),
                ("num", "passthrough", ["month_sin", "month_cos", "year"]),
            ],
            sparse_threshold=1.0,
        )

    if name == "R3_target_enc":
        # TargetEncoder is fitted on the training partition only; its
        # fit_transform uses internal cross-fitting to avoid over-optimistic
        # encodings, and unseen categories are encoded with the training mean
        # (integer day counts must be declared continuous, otherwise they
        # would be detected as a multiclass target)
        target_type = "continuous" if task == "regression" else "auto"
        return ColumnTransformer(
            [
                ("te", TargetEncoder(target_type=target_type,
                                     cv=KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)),
                 ["unit_key", "inst_diag"]),
                ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), ["age_group", "sex"]),
                ("num", "passthrough", ["month_sin", "month_cos"]),
            ],
            sparse_threshold=0.0,
        )

    raise ValueError(f"unknown representation: {name}")


# ----------------------------------------------------------------------
# One-Rule classifier
# ----------------------------------------------------------------------
class OneRClassifier(ClassifierMixin, BaseEstimator):
    """
    One-Rule (1R) classifier.

    For each candidate categorical feature, a contingency matrix is built
    with DuckDB PIVOT (feature values as rows, target classes as columns,
    frequencies as entries). Each feature value (block) predicts its
    majority class; the block error is the row total minus the majority
    count. The feature with the lowest total training error is selected.

    Deterministic tie resolution:
      - majority class within a block: first class in sorted class order
      - selected feature: lowest error, then the order given in `features`
      - global majority class: first class in sorted class order

    Previously unseen feature values predict the global training majority.
    """

    def __init__(self, features=None):
        self.features = features

    @staticmethod
    def _contingency_matrix(feature_values, target_values, class_labels):
        """Build one contingency matrix with DuckDB PIVOT."""
        data = pd.DataFrame({"feature_value": feature_values, "target": target_values})
        con = duckdb.connect()
        try:
            con.register("train_data", data)
            matrix = con.sql("""
                PIVOT train_data
                ON target
                USING COUNT(*)
                GROUP BY feature_value
                ORDER BY feature_value
            """).df()
        finally:
            con.close()
        matrix = matrix.set_index("feature_value")
        # fixed (sorted) class order -> deterministic idxmax tie-breaking
        matrix = matrix.reindex(columns=class_labels, fill_value=0).fillna(0).astype("int64")
        matrix.columns.name = "target"
        return matrix

    def fit(self, X, y):
        X = pd.DataFrame(X).reset_index(drop=True)
        y = pd.Series(np.asarray(y)).reset_index(drop=True)
        features = list(self.features) if self.features is not None else list(X.columns)

        # classes in sorted order; PIVOT column names are their string labels
        self.classes_ = np.array(sorted(y.unique()))
        class_labels = [str(c) for c in self.classes_]
        label_to_class = dict(zip(class_labels, self.classes_))

        class_counts = y.value_counts().reindex(self.classes_)
        self.majority_class_ = self.classes_[int(np.argmax(class_counts.to_numpy()))]
        self.n_train_ = len(y)
        self.baseline_errors_ = int(self.n_train_ - class_counts.max())

        self.contingency_matrices_ = {}
        self.rules_ = {}
        errors = {}

        for feature in features:
            matrix = self._contingency_matrix(X[feature].astype(str), y.astype(str), class_labels)
            block_majority = matrix.idxmax(axis=1)            # first max in sorted class order
            block_errors = matrix.sum(axis=1) - matrix.max(axis=1)

            self.contingency_matrices_[feature] = matrix
            self.rules_[feature] = block_majority.map(label_to_class).to_dict()
            errors[feature] = int(block_errors.sum())

        self.feature_errors_ = pd.Series(errors, name="training_errors")
        # lowest error; ties resolved by the order in `features` (stable sort)
        order = sorted(range(len(features)), key=lambda i: (errors[features[i]], i))
        self.selected_feature_ = features[order[0]]
        self.rule_ = self.rules_[self.selected_feature_]
        return self

    def predict(self, X):
        X = pd.DataFrame(X)
        values = X[self.selected_feature_].astype(str)
        predictions = [self.rule_.get(v, self.majority_class_) for v in values]
        return np.asarray(predictions, dtype=self.classes_.dtype)

    def rule_table(self):
        """Contingency matrix of the selected feature, with majority class and errors."""
        matrix = self.contingency_matrices_[self.selected_feature_].copy()
        table = matrix.copy()
        table["n_observations"] = matrix.sum(axis=1)
        table["y_pred"] = pd.Series(self.rule_)
        table["n_errors"] = matrix.sum(axis=1) - matrix.max(axis=1)
        return table


# ----------------------------------------------------------------------
# training subsample (computational budget for kNN on one-hot features)
# ----------------------------------------------------------------------
class TrainingSubsample(BaseEstimator):
    """
    Fit the wrapped estimator on a reproducible random subsample of at most
    `max_samples` training observations (fixed random_state).

    Used only where the full training partition is computationally
    prohibitive (kNN with high-dimensional one-hot features, whose
    brute-force prediction cost grows with the number of stored samples).
    """

    def __init__(self, estimator, max_samples=40000, random_state=RANDOM_STATE):
        self.estimator = estimator
        self.max_samples = max_samples
        self.random_state = random_state

    def fit(self, X, y):
        X = pd.DataFrame(X).reset_index(drop=True)
        y = pd.Series(np.asarray(y))
        if len(X) > self.max_samples:
            rng = np.random.default_rng(self.random_state)
            idx = np.sort(rng.choice(len(X), size=self.max_samples, replace=False))
            X, y = X.iloc[idx], y.iloc[idx]
        self.estimator_ = clone(self.estimator).fit(X, y)
        if hasattr(self.estimator_, "classes_"):
            self.classes_ = self.estimator_.classes_
        return self

    def predict(self, X):
        return self.estimator_.predict(X)


# ----------------------------------------------------------------------
# candidate models
# ----------------------------------------------------------------------
def make_estimator(task, model, params=None):
    """Return the learner for a task ('classification' | 'regression')."""
    params = dict(params or {})
    log_target = params.pop("log_target", False)

    if task == "classification":
        learners = {
            "Baseline": lambda: DummyClassifier(strategy="most_frequent"),
            "OneR": lambda: OneRClassifier(features=ONER_FEATURES),
            "DecisionTree": lambda: DecisionTreeClassifier(random_state=RANDOM_STATE, **params),
            "kNN": lambda: KNeighborsClassifier(n_jobs=-1, **params),
            "RandomForest": lambda: RandomForestClassifier(random_state=RANDOM_STATE, n_jobs=-1, **params),
        }
    else:
        learners = {
            "Baseline": lambda: DummyRegressor(strategy="mean"),
            "DecisionTree": lambda: DecisionTreeRegressor(random_state=RANDOM_STATE, **params),
            "kNN": lambda: KNeighborsRegressor(n_jobs=-1, **params),
            "RandomForest": lambda: RandomForestRegressor(random_state=RANDOM_STATE, n_jobs=-1, **params),
        }

    estimator = learners[model]()
    if task == "regression" and log_target:
        # learn log1p(num_inpatient_day) and predict back in days
        estimator = TransformedTargetRegressor(
            regressor=estimator, func=np.log1p, inverse_func=np.expm1, check_inverse=False
        )
    return estimator


def build_pipeline(task, representation, model, params=None):
    """
    Build a complete, reproducible pipeline:
      raw observation-unit attributes -> derived features
      -> representation (fitted on training data only) -> learner
    """
    params = dict(params or {})
    max_train_samples = params.pop("max_train_samples", None)

    steps = [("features", ObservationUnitFeatures())]

    if model == "OneR":
        # 1R works directly on the categorical attributes
        steps.append(("model", make_estimator(task, model, params)))
        return Pipeline(steps)

    steps.append(("representation", make_representation(representation, task)))
    if model == "kNN":
        # distance-based learner: features must share the same scale
        steps.append(("scaler", StandardScaler(with_mean=representation == "R3_target_enc")))
    steps.append(("model", make_estimator(task, model, params)))
    pipeline = Pipeline(steps)

    if max_train_samples is not None:
        return TrainingSubsample(pipeline, max_samples=max_train_samples)
    return pipeline
