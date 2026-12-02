"""Deployed-build label for the dashboard (FIX Dec 2, Liam: the
Dec 2 7:30 PM error kept appearing after a fix was pushed, and
nobody could tell from the screen whether the running app had the
fix). The clock header renders BUILD_LABEL so the deployed version
is visible on every page. Update this label in the same push as
any app fix — it is the only thing that proves which build is
live. Never raises; never touches data or keys."""

BUILD_LABEL = "2026-12-02 refix — keys pre-flight + graceful degradation"
BUILD_DATE = "2026-12-02"
