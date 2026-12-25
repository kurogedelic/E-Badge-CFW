FROM --platform=linux/amd64 ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      make git python3 python3-pip xz-utils ca-certificates file bsdmainutils libsm6 libice6 libx11-6 libxext6 libxrender1 libglib2.0-0 libfontconfig1 libfreetype6 libegl1 libgl1 libdrm2 libgbm1 libxkbcommon0 libdbus-1-3 \
    && rm -rf /var/lib/apt/lists/*
COPY linux-toolchain.tar.xz linux-postbuild.tar.xz /tmp/
RUN mkdir -p /opt/jieli /opt/jieli-post \
 && tar -xJf /tmp/linux-toolchain.tar.xz -C /opt/jieli --strip-components=1 \
 && tar -xJf /tmp/linux-postbuild.tar.xz -C /opt/jieli-post --strip-components=1 \
 && rm /tmp/*.tar.xz
RUN pip3 install --no-cache-dir crcmod pyyaml
ENV PATH=/opt/jieli/pi32v2/bin:$PATH
WORKDIR /w
