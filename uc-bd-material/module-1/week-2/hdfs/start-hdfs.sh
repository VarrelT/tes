#!/bin/bash

echo "Starting HDFS NameNode and YARN ResourceManager..."

set -e

# ensure dirs exist and correct permissions
mkdir -p /opt/hadoop/data/nameNode
mkdir -p /opt/hadoop/data/tmp
chown -R root:root /opt/hadoop/data || true

# Format NameNode only if not formatted
if [ ! -d "/opt/hadoop/data/nameNode/current" ]; then
  echo "Formatting NameNode..."
  hdfs namenode -format -force -nonInteractive
else
  echo "NameNode metadata found, skipping format."
fi

# Start NameNode in background
echo "Starting NameNode..."
hdfs namenode


# Start YARN ResourceManager
# echo "Starting YARN ResourceManager..."
# yarn resourcemanager

# echo "NameNode Web UI: http://localhost:9870"
# echo "ResourceManager Web UI: http://localhost:8088"

# tail logs to keep container running and help debugging
# tail -F /opt/hadoop/logs/* || true


# if [ ! -d "/opt/hadoop/data/nameNode/current" ]; then
#     echo "Formatting NameNode..."
#     hdfs namenode -format -force -nonInteractive;
# fi
# hdfs namenode