# ============================================================
#  BDP Stack — Makefile
#  
#  HOW TO USE:
#    make start     → start everything (HDFS + Hive + Jupyter)
#    make stop      → stop everything
#    make status    → check what's running
#    make help      → show all commands
# ============================================================

# ── Tool shortcuts ───────────────────────────────────────────
COMPOSE      = docker compose
COMPOSE_TOOL = docker compose --profile tool

# ── URLs ─────────────────────────────────────────────────────
HDFS_UI = http://localhost:9870/explorer.html

# ── Terminal colours ─────────────────────────────────────────
GREEN  = \033[0;32m
YELLOW = \033[1;33m
CYAN   = \033[0;36m
RESET  = \033[0m

# .PHONY tells make these are commands, not file names
.PHONY: start stop status help \
        start-hdfs start-hive start-jupyter \
        wait-hdfs

# ============================================================
#  START EVERYTHING  (run: make start)
# ============================================================
start: start-hdfs start-hive start-jupyter

# ============================================================
#  STEP 1 — Start HDFS
#  Starts NameNode (the "boss") and DataNodes (the "workers")
# ============================================================
start-hdfs:
	@echo "$(CYAN)--- Step 1: Starting HDFS ---$(RESET)"
	$(COMPOSE) up -d namenode datanode1 datanode2 datanode3
	@$(MAKE) --no-print-directory wait-hdfs
	@echo "$(GREEN)HDFS is ready! Open: $(HDFS_UI)$(RESET)"
	@echo ""

# Wait until HDFS finishes its startup checks (safe mode = OFF)
wait-hdfs:
	@echo "$(YELLOW)Waiting for HDFS to finish starting up...$(RESET)"
	@for i in $$(seq 1 30); do \
		STATUS=$$(docker exec namenode hdfs dfsadmin -safemode get 2>/dev/null || echo "waiting"); \
		echo "  $$STATUS"; \
		echo "$$STATUS" | grep -q "OFF" && exit 0; \
		sleep 3; \
	done; \
	echo "$(YELLOW)Warning: HDFS took too long — it may still be starting.$(RESET)"

# ============================================================
#  STEP 2 — Start Hive
#  Must start in order: Database → Metastore → HiveServer2
# ============================================================
start-hive:
	@echo "$(CYAN)--- Step 2: Starting Hive ---$(RESET)"

	@echo "  [1/3] Starting database (PostgreSQL)..."
	$(COMPOSE) up -d hive-metastore-postgresql
	@sleep 10

	@echo "  [2/3] Starting Hive Metastore..."
	$(COMPOSE) up -d hive-metastore
	@sleep 15

	@echo "  [3/3] Starting HiveServer2 and Hive CLI..."
	$(COMPOSE_TOOL) up -d hiveserver2 hive-cli

	@echo "$(GREEN)Hive is ready!$(RESET)"
	@echo ""

# ============================================================
#  STEP 3 — Start Jupyter Notebook
#  Runs in the foreground so you can see logs and open the URL
# ============================================================
start-jupyter:
	@echo "$(CYAN)--- Step 3: Starting Jupyter Notebook ---$(RESET)"
	@echo "$(YELLOW)Jupyter will run here. Press Ctrl+C to stop it.$(RESET)"
	$(COMPOSE) up --build jupyter

# ============================================================
#  STOP EVERYTHING  (run: make stop)
# ============================================================
stop:
	@echo "$(YELLOW)Stopping all services...$(RESET)"
	$(COMPOSE_TOOL) down
	$(COMPOSE) down
	@echo "$(GREEN)All services stopped.$(RESET)"

# ============================================================
#  CHECK STATUS  (run: make status)
# ============================================================
status:
	@echo "$(CYAN)Containers currently running:$(RESET)"
	$(COMPOSE) ps

# ============================================================
#  HELP  (run: make help)
# ============================================================
help:
	@echo ""
	@echo "  Available commands:"
	@echo ""
	@echo "  make start          Start the full stack (HDFS + Hive + Jupyter)"
	@echo "  make stop           Stop and remove all containers"
	@echo "  make status         Show which containers are running"
	@echo ""
	@echo "  Start services one by one:"
	@echo "  make start-hdfs     Start HDFS only (NameNode + DataNodes)"
	@echo "  make start-hive     Start Hive only (DB + Metastore + Server)"
	@echo "  make start-jupyter  Start Jupyter Notebook only"
	@echo ""
