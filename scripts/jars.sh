set -eu
mkdir -p jars
for jar in io/delta/delta-spark_2.12/3.3.1/delta-spark_2.12-3.3.1 io/delta/delta-storage/3.3.1/delta-storage-3.3.1 org/postgresql/postgresql/42.7.5/postgresql-42.7.5; do
curl --retry 2 -fsSL "https://repo.maven.apache.org/maven2/$jar.jar" -o "jars/$(basename "$jar").jar"
done
