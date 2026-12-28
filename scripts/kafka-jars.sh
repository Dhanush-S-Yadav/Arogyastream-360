set -eu
for jar in org/apache/spark/spark-sql-kafka-0-10_2.12/3.5.5/spark-sql-kafka-0-10_2.12-3.5.5 org/apache/spark/spark-token-provider-kafka-0-10_2.12/3.5.5/spark-token-provider-kafka-0-10_2.12-3.5.5 org/apache/kafka/kafka-clients/3.4.1/kafka-clients-3.4.1 org/apache/commons/commons-pool2/2.11.1/commons-pool2-2.11.1; do
curl --retry 2 -fsSL "https://repo.maven.apache.org/maven2/$jar.jar" -o "jars/$(basename "$jar").jar"
done
