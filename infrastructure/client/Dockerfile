FROM bde2020/hadoop-base:2.0.0-hadoop3.2.1-java8

ENV PIG_VERSION=0.17.0
ENV PIG_HOME=/opt/pig
ENV PATH=/opt/conda/bin:$PIG_HOME/bin:$PATH

# Debian Stretch is EOL; point apt to archive.debian.org
RUN sed -i 's|deb.debian.org|archive.debian.org|g; s|security.debian.org|archive.debian.org|g; /stretch-updates/d' /etc/apt/sources.list \
    && echo 'Acquire::Check-Valid-Until "false";' > /etc/apt/apt.conf.d/99no-check-valid-until \
    && apt-get update && apt-get install -y --no-install-recommends --allow-unauthenticated \
       curl wget bzip2 ca-certificates maven \
    && rm -rf /var/lib/apt/lists/*

# Install Apache Pig 0.17.0
RUN wget -q https://archive.apache.org/dist/pig/pig-${PIG_VERSION}/pig-${PIG_VERSION}.tar.gz \
    && tar -xzf pig-${PIG_VERSION}.tar.gz -C /opt \
    && mv /opt/pig-${PIG_VERSION} ${PIG_HOME} \
    && rm pig-${PIG_VERSION}.tar.gz

# Install Miniconda (Python 3.10) for modern networkx, matplotlib, pandas, scipy
RUN wget -q https://repo.anaconda.com/miniconda/Miniconda3-py310_24.9.2-0-Linux-x86_64.sh -O /tmp/miniconda.sh \
    && bash /tmp/miniconda.sh -b -p /opt/conda \
    && rm /tmp/miniconda.sh

RUN conda install -y networkx matplotlib pandas scipy seaborn \
    && conda clean -afy

WORKDIR /workspace
CMD ["sleep", "infinity"]
