#!/bin/bash

set -e

poetry install --with test --no-root
poetry run coverage erase
poetry run coverage run -m unittest discover tests
poetry run coverage report
poetry run coverage html
