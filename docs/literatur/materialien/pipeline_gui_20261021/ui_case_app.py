"""Minimal real pipeline view for AppTest; no active GUI is changed."""
import os
from pathlib import Path
from types import SimpleNamespace
import sys
import streamlit as st

base = Path(__file__).parents[1]
root = Path(os.environ["H2_REPO_ROOT"])
sys.path.insert(0, str(base / "staged"))
sys.path.append(str(root))
from gui.case_study_registry import load_registry
from gui.pipeline_view import render

registry = load_registry(root, root / "gui/case_studies.json")
study = st.session_state.get("qa_study", "eu_2024")
site_id = st.session_state.get("qa_site", "huelva_la_rabida")
site = registry.get_site(study, site_id)
render(SimpleNamespace(REPO=root), registry, site, "qa:" + study + ":" + site_id)
