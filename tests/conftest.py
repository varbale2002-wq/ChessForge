import os

# Run Qt without a real screen, so GUI tests also work in terminals and CI.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
