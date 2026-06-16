#!/bin/bash
# Local Roblox Test Harness Setup Script for SuperInstance Craftmind
set -e

echo "=== Installing Roblox Test Harness Dependencies ==="
apt update && apt install -y lua5.1 luarocks wget
luarocks install http
luarocks install luv
luarocks install luajson

# Download headless Roblox test server binaries
echo "=== Downloading Headless Roblox Test Server ==="
mkdir -p /opt/roblox-headless
cd /opt/roblox-headless
wget -q https://github.com/MaximumADHD/Roblox-Studio-Mod-Manager/raw/main/Artifacts/roblox-player.tar.gz
tar xzf roblox-player.tar.gz
rm roblox-player.tar.gz

echo "=== Copying Test Harness Files ==="
cp /home/phoenix/.openclaw/workspace/roblox-headless/roblox-test-harness.lua /opt/roblox-headless/
cp /home/phoenix/.openclaw/workspace/roblox-headless/docker-compose.yml /opt/roblox-headless/

echo "=== Install Complete! ==="
echo "To run tests: cd /opt/roblox-headless && ./RobloxPlayer --headless -j roblox-test-harness.lua"
