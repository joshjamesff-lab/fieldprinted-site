#!/bin/bash
# Double-click me on the Mac to put the site live. (First time: right-click > Open.)
cd "$(dirname "$0")" && bash deploy.sh
echo; read -r -p "Press Enter to close this window."
