FROM bde2020/hadoop-base:2.0.0-hadoop3.2.1-java8

ENV PIG_VERSION=0.17.0
ENV PIG_HOME=/opt/pig
ENV PATH=$PIG_HOME/bin:$PATH

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl wget maven python3 python3-pip python3-dev build-essential \
    && rm -rf /var/lib/apt/lists/*

RUN wget -q https://archive.apache.org/dist/pig/pig-${PIG_VERSION}/pig-${PIG_VERSION}.tar.gz \
    && tar -xzf pig-${PIG_VERSION}.tar.gz -C /opt \
    && mv /opt/pig-${PIG_VERSION} ${PIG_HOME} \
    && rm pig-${PIG_VERSION}.tar.gz

COPY requirements.txt /tmp/requirements.txt
RUN pip3 install --no-cache-dir -r /tmp/requirements.txt

WORKDIR /workspace
CMD ["sleep", "infinity"]
