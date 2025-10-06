#!/bin/bash
# Wrapper script to run annotation tool with virtual display
xvfb-run -a python3 annotate_actions.py "$@"