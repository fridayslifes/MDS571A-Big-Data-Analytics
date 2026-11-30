FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV JAVA_HOME=/usr/lib/jvm/java-8-openjdk-arm64
ENV HADOOP_HOME=/opt/hadoop
ENV PATH=$PATH:$JAVA_HOME/bin:$HADOOP_HOME/bin:$HADOOP_HOME/sbin
ENV HADOOP_CONF_DIR=$HADOOP_HOME/etc/hadoop

RUN apt-get update && apt-get install -y --no-install-recommends \
    openjdk-8-jdk openssh-server openssh-client rsync curl wget \
    ca-certificates procps tree nano vim net-tools python3 python3-pip less file xz-utils \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /opt/hadoop-dl && cd /opt/hadoop-dl && \
    curl -fL -o hadoop-3.3.6.tar.gz https://archive.apache.org/dist/hadoop/common/hadoop-3.3.6/hadoop-3.3.6.tar.gz && \
    tar -xzf hadoop-3.3.6.tar.gz -C /opt && ln -s /opt/hadoop-3.3.6 /opt/hadoop && rm -rf /opt/hadoop-dl

RUN mkdir -p /root/.ssh && chmod 700 /root/.ssh && \
    ssh-keygen -t rsa -P "" -f /root/.ssh/id_rsa -q && \
    cat /root/.ssh/id_rsa.pub >> /root/.ssh/authorized_keys && \
    chmod 600 /root/.ssh/authorized_keys && \
    echo "StrictHostKeyChecking no" >> /root/.ssh/config && \
    chmod 600 /root/.ssh/config && \
    mkdir -p /opt/hadoop/logs /tmp/hadoop-root && \
    printf 'export JAVA_HOME=%s\nexport HADOOP_HOME=%s\nexport PATH=$PATH:$JAVA_HOME/bin:$HADOOP_HOME/bin:$HADOOP_HOME/sbin\n' "$JAVA_HOME" "$HADOOP_HOME" > /root/.bashrc

COPY core-site.xml /opt/hadoop/etc/hadoop/core-site.xml
COPY hdfs-site.xml /opt/hadoop/etc/hadoop/hdfs-site.xml
COPY mapred-site.xml /opt/hadoop/etc/hadoop/mapred-site.xml
COPY yarn-site.xml /opt/hadoop/etc/hadoop/yarn-site.xml
COPY hadoop-env.sh /opt/hadoop/etc/hadoop/hadoop-env.sh

WORKDIR /root
CMD ["/bin/bash"]
