set -eu
export JAVA_HOME=$(python -c 'import jdk4py;print(jdk4py.JAVA_HOME)')
export KAFKA_HEAP_OPTS="-Xms128m -Xmx384m"
k=${KAFKA_HOME:?}
dir=$(mktemp -d)
sed -e "s|^log.dirs=.*|log.dirs=$dir/logs|" -e 's|^listeners=.*|listeners=PLAINTEXT://127.0.0.1:9092,CONTROLLER://127.0.0.1:9093|' "$k/config/kraft/server.properties" > "$dir/server.properties"
"$k/bin/kafka-storage.sh" format -t "$("$k/bin/kafka-storage.sh" random-uuid)" -c "$dir/server.properties"
"$k/bin/kafka-server-start.sh" "$dir/server.properties" > "$dir/server.log" 2>&1 &
pid=$!
trap 'kill "$pid" || true' EXIT
echo "$dir"
mkdir -p data/stream
sleep 7
STREAM_ROOT=$dir/results python stream.py test
cp "$dir/results/metrics.ndjson" data/stream/metrics.ndjson
