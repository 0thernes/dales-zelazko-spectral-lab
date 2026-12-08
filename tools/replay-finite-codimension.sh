#!/usr/bin/env bash
# Retain the command published with the finite-codimension formalization.
exec bash "$(dirname "$0")/replay-module.sh" "$@"
