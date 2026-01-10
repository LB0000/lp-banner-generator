#!/bin/bash
# Streamlit Cloud setup script
# This will be executed automatically before the app starts

echo "Installing Playwright browsers..."
playwright install chromium chromium-headless-shell
echo "Playwright installation complete!"
