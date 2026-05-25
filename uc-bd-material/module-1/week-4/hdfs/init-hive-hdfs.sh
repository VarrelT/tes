#!/bin/bash
set -e

echo "Waiting for HDFS to leave safemode..."

until hdfs dfsadmin -safemode get | grep -q OFF; do
  sleep 5
done

echo "HDFS is ready."

echo "Creating Hive directories..."

hdfs dfs -mkdir -p /tmp
hdfs dfs -chmod -R 1777 /tmp

hdfs dfs -mkdir -p /user/hive/warehouse
hdfs dfs -chmod -R 1777 /user/hive/warehouse

echo "Done."
hdfs dfs -ls /