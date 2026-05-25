## Troubleshooting

### 0) One rule before debugging

Many issues are caused by **starting in the wrong order** or **not starting the `tool` profile**.

**Correct startup (recommended):**

```bash
docker compose up -d namenode datanode1 datanode2 datanode3
docker compose up hdfs-init
docker compose up -d hive-metastore-postgresql hive-metastore
docker compose --profile tool up -d hiveserver2 hive-cli
```

---

### A) Beeline: `Connection refused` to `hiveserver2:10000`

**Symptoms**

* Beeline shows:

  * `java.net.ConnectException: Connection refused`
  * or `TTransportException ... Connection refused`

**Meaning**

* HiveServer2 is not listening on port `10000` (HS2 is down or stuck during init).

**Checks**

```bash
docker compose ps hiveserver2
docker exec -it hiveserver2 bash -lc "echo > /dev/tcp/localhost/10000 && echo OPEN || echo CLOSED"
```

**Fix**

1. Ensure you started the **tool profile** (common student mistake):

```bash
docker compose --profile tool up -d hiveserver2 hive-cli
```

2. Read the real HS2 error (stdout often doesn’t show it):

```bash
docker exec -it hiveserver2 bash -lc "tail -n 200 /tmp/hive/hive.log"
```

---

### B) HiveServer2 stuck in retry loop due to Metastore connection

**Symptoms**

* `/tmp/hive/hive.log` shows:

  * `Could not connect to meta store ... Connection refused`
* HS2 never opens 10000/10002.

**Meaning**

* Metastore isn’t ready / not reachable when HS2 starts.

**Checks**

```bash
docker compose ps hive-metastore
docker exec -it hiveserver2 bash -lc "echo > /dev/tcp/hive-metastore/9083 && echo METASTORE_OK || echo METASTORE_FAIL"
```

**Fix**

* Restart metastore, then HS2:

```bash
docker compose restart hive-metastore
docker compose --profile tool restart hiveserver2
```

**Best practice fix**

* Add a real metastore healthcheck and change HS2 `depends_on` to `service_healthy` (Thrift port 9083).

---

### C) HiveServer2 fails with notification event poll error

**Symptoms**

* `/tmp/hive/hive.log` shows:

  * `Error initializing notification event poll`
  * `Internal error processing get_current_notificationEventId`

**Meaning**

* Metastore notification event API is not working in this minimal docker setup.
* HS2 treats this as fatal and retries forever.

**Fix (recommended for teaching/dev)**
Disable notification event polling in `hive-site.xml` (mounted into both metastore & HS2), add:

```xml
<property>
  <name>hive.metastore.client.notification.events</name>
  <value>false</value>
</property>
```

If needed, use the “hammer” set:

```xml
<property>
  <name>hive.metastore.event.db.notification.api</name>
  <value>false</value>
</property>
<property>
  <name>hive.metastore.notifications.add.thrift.objects</name>
  <value>false</value>
</property>
```

Restart:

```bash
docker compose restart hive-metastore
docker compose --profile tool restart hiveserver2
```

---

### D) Beeline connects but fails: `User: hive is not allowed to impersonate root`

**Symptoms**

* Beeline error:

  * `AuthorizationException: User: hive is not allowed to impersonate root`

**Meaning**

* HS2 runs as OS user `hive` and tries to **proxy/impersonate** the username you typed (e.g., `root`).
* Hadoop proxyuser rules are not configured.

**Fix option 1 (recommended): allow proxyuser in `core-site.xml`**
Add to `hadoop_config/core-site.xml`:

```xml
<property>
  <name>hadoop.proxyuser.hive.hosts</name>
  <value>*</value>
</property>
<property>
  <name>hadoop.proxyuser.hive.groups</name>
  <value>*</value>
</property>
```

Restart:

```bash
docker compose restart namenode
docker compose --profile tool restart hiveserver2
```

**Fix option 2: disable doAs impersonation in HS2**
Add to `hive-site.xml`:

```xml
<property>
  <name>hive.server2.enable.doAs</name>
  <value>false</value>
</property>
```

Restart:

```bash
docker compose --profile tool restart hiveserver2
```

---

### E) Beeline fails even with user `hive`: `not allowed to impersonate hive`

**Symptoms**

* `User: hive is not allowed to impersonate hive`

**Meaning**

* `doAs` is enabled and Hadoop still enforces proxyuser even when proxying to the same name.

**Fix**
Use either of the two fixes above:

* add `hadoop.proxyuser.hive.*` in core-site.xml, **or**
* `hive.server2.enable.doAs=false`

---

### F) HDFS init script errors like `chmod ... /tmp/ks-script-... Operation not permitted`

**Symptoms**

* Error mentions local `/tmp/ks-script-...` (NOT HDFS).

**Meaning**

* You accidentally ran Linux `chmod` on container filesystem, not HDFS
* Or you ran the init script in a container without proper Hadoop config.

**Fix**

* Always create dirs in **HDFS** using:

```bash
hdfs dfs -mkdir -p /tmp /user/hive/warehouse
hdfs dfs -chmod 1777 /tmp
hdfs dfs -chmod 1777 /user/hive/warehouse
```

* Ensure `hdfs-init` mounts Hadoop conf and sets `HADOOP_CONF_DIR`.

---

### G) HS2 “PID file” error: `HiveServer2 running as process X. Stop it first.`

**Symptoms**

* HS2 refuses to start due to existing PID file.

**Meaning**

* A stale `hiveserver2.pid` persisted (often because you mounted the whole conf directory and it stored runtime artifacts).

**Fix**

* Mount **only** `hive-site.xml` into `/opt/hive/conf/` (not the whole directory).
* If already stuck, recreate container:

```bash
docker compose --profile tool rm -sf hiveserver2
docker compose --profile tool up -d hiveserver2
```

---

### H) “HADOOP_CONF_DIR may be incomplete” warning

**Symptoms**

* Warning during startup/logs.

**Meaning**

* Often just missing `log4j.properties` (harmless), OR missing core Hadoop configs.

**Checks**

```bash
docker exec -it hiveserver2 bash -lc "ls -lah /opt/hadoop/etc/hadoop; grep -R fs.defaultFS -n /opt/hadoop/etc/hadoop/core-site.xml"
```

**Fix**

* Ensure `core-site.xml` and `hdfs-site.xml` exist in `hadoop_config/` and are mounted.

---

### Quick “doctor” commands (copy/paste)

These 6 commands diagnose 90% of issues:

```bash
docker compose ps
docker exec -it hiveserver2 bash -lc "echo > /dev/tcp/localhost/10000 && echo HS2_10000_OPEN || echo HS2_10000_CLOSED"
docker exec -it hiveserver2 bash -lc "tail -n 120 /tmp/hive/hive.log"
docker exec -it hiveserver2 bash -lc "echo > /dev/tcp/hive-metastore/9083 && echo METASTORE_OK || echo METASTORE_FAIL"
docker exec -it namenode hdfs dfs -ls /tmp
docker exec -it namenode hdfs dfs -ls /user/hive/warehouse
```