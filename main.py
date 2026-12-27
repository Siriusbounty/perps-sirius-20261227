#!/usr/bin/env python3
"""Sandbox entrypoint: copy PREDICTED.json to /output, nothing else."""
import shutil

shutil.copyfile("PREDICTED.json", "/output/PREDICTED.json")
