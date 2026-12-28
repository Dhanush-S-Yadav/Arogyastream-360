set -eu
temp=$(mktemp -d)
sed -e 's/api:8000/127.0.0.1:18000/' -e 's/15s/2s/' infrastructure/prometheus.yml > "$temp/prom.yml"
cp -r infrastructure/grafana "$temp/config"
sed -i "s|path: /dashboards|path: $PWD/infrastructure/dashboards|" "$temp/config/dashboards/main.yml"
sed -i 's/prometheus:9090/127.0.0.1:19090/' "$temp/config/datasources/main.yml"
python -m uvicorn backend.app:app --host 127.0.0.1 --port 18000 > "$temp/api.log" 2>&1 &
api=$!
"$PROM_HOME/prometheus" --config.file="$temp/prom.yml" --storage.tsdb.path="$temp/prom" --web.listen-address=127.0.0.1:19090 > "$temp/prom.log" 2>&1 &
prom=$!
export GF_PATHS_DATA=$temp/gf GF_PATHS_PROVISIONING=$temp/config GF_SERVER_HTTP_ADDR=127.0.0.1 GF_SERVER_HTTP_PORT=13000 GF_ANALYTICS_REPORTING_ENABLED=false GF_ANALYTICS_CHECK_FOR_UPDATES=false GF_PLUGINS_PREINSTALL_DISABLED=true
export GF_SECURITY_ADMIN_PASSWORD=$(python -c 'import secrets; print(secrets.token_hex())')
"$GF_HOME/bin/grafana" server --homepath "$GF_HOME" > "$temp/gf.log" 2>&1 &
gf=$!
trap 'kill "$api" "$prom" "$gf" || true' EXIT
echo "$temp"
python - <<'PY'
import time,os,httpx
for _ in range(45):
    try:
        assert httpx.get("http://127.0.0.1:18000/ready").is_success
        assert httpx.get("http://127.0.0.1:18000/").is_success
        data=httpx.get("http://127.0.0.1:19090/api/v1/query",params={"query":"arogya_quality"}).json()["data"]["result"]
        assert float(data[0]["value"][1])>0.98
        dashboard=httpx.get("http://127.0.0.1:13000/api/dashboards/uid/arogya360",auth=("admin",os.environ["GF_SECURITY_ADMIN_PASSWORD"])).json()["dashboard"]
        assert len(dashboard["panels"])==9
        print("PASS API, Prometheus sample",data[0]["value"][1],"Grafana",dashboard["title"])
        break
    except (httpx.HTTPError,AssertionError,IndexError,KeyError,ValueError): time.sleep(2)
else: raise TimeoutError("Inspect per-service logs")
PY
