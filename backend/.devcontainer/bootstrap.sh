#!/bin/bash

uv venv --force --clear 
uv sync --frozen

sudo apt update
sudo apt upgrade -y 
sudo apt install -y postgresql