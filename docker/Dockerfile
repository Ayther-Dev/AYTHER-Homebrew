# AYTHER-Homebrew build & verification image
# Base: Ubuntu 24.04 LTS + SGDK v2.11 (ef9292c03fe33a2f8af3a2589ab856a53dcef35c)

FROM ghcr.io/stephane-d/sgdk-m68k-gcc:latest@sha256:c9a032de82a1e7294852bbfb509d73709a1e03b48d543a1bab4333986698b11d AS m68k-toolchain

FROM ubuntu:24.04@sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391

ARG DEBIAN_FRONTEND=noninteractive
ARG SGDK_TAG=v2.11
ARG SGDK_COMMIT=ef9292c03fe33a2f8af3a2589ab856a53dcef35c
ARG CMAKE_VERSION=3.31.7
ARG CMAKE_SHA256=14e15d0b445dbeac686acc13fe13b3135e8307f69ccf4c5c91403996ce5aa2d4
ARG CLANG_FORMAT_VERSION=18.1.8

LABEL org.opencontainers.image.title="ayther-homebrew-sgdk" \
      org.opencontainers.image.description="Reproducible build and CI environment for AYTHER-Homebrew (SGDK v2.11)" \
      org.opencontainers.image.source="https://github.com/Ayther-Dev/AYTHER-Homebrew" \
      sgdk.version="${SGDK_TAG}" \
      sgdk.commit="${SGDK_COMMIT}"

# 1. Host toolchain, Python 3.12, cppcheck, and OpenJDK (for SGDK rescomp/sizebnd)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    git \
    make \
    xz-utils \
    build-essential \
    gcc=4:13.2.0-7ubuntu1 \
    g++=4:13.2.0-7ubuntu1 \
    gcc-multilib \
    g++-multilib \
    musl \
    cppcheck=2.13.0-2ubuntu3 \
    python3=3.12.3-0ubuntu2.1 \
    python3-pip \
    python3-venv \
    python-is-python3 \
    openjdk-21-jre-headless \
    && rm -rf /var/lib/apt/lists/*

# 2. Pinned CMake 3.31.7
RUN curl -fsSL "https://github.com/Kitware/CMake/releases/download/v${CMAKE_VERSION}/cmake-${CMAKE_VERSION}-linux-x86_64.tar.gz" -o /tmp/cmake.tar.gz \
    && echo "${CMAKE_SHA256}  /tmp/cmake.tar.gz" | sha256sum -c - \
    && tar -xzf /tmp/cmake.tar.gz -C /opt \
    && ln -s "/opt/cmake-${CMAKE_VERSION}-linux-x86_64/bin/cmake" /usr/local/bin/cmake \
    && ln -s "/opt/cmake-${CMAKE_VERSION}-linux-x86_64/bin/ctest" /usr/local/bin/ctest \
    && rm -f /tmp/cmake.tar.gz

# 3. Pinned clang-format 18.1.8
RUN pip3 install --break-system-packages --no-cache-dir "clang-format==${CLANG_FORMAT_VERSION}"

# 4. m68k-elf GCC toolchain (13.2.0)
COPY --from=m68k-toolchain /m68k /opt/m68k
ENV PATH="/opt/m68k/bin:/opt/sgdk/bin:${PATH}"

# 5. SGDK v2.11 (tag + verified commit)
ENV GDK=/opt/sgdk
RUN git clone --depth 1 --branch "${SGDK_TAG}" https://github.com/Stephane-D/SGDK.git "${GDK}" \
    && test "$(git -C "${GDK}" rev-parse HEAD)" = "${SGDK_COMMIT}" \
    && rm -rf "${GDK}/.git"

# 6. Build SGDK native Linux tools and libmd.a
RUN cmake -S "${GDK}/tools/bintos/src" -B /tmp/build-bintos \
    && cmake --build /tmp/build-bintos \
    && install -m 0755 /tmp/build-bintos/bintos "${GDK}/bin/bintos" \
    && cmake -S "${GDK}/tools/xgmtool/src" -B /tmp/build-xgmtool \
    && cmake --build /tmp/build-xgmtool \
    && install -m 0755 /tmp/build-xgmtool/xgmtool "${GDK}/bin/xgmtool" \
    && make -C "${GDK}/tools/sjasm/src" \
    && install -m 0755 "${GDK}/tools/sjasm/src/sjasm" "${GDK}/bin/sjasm" \
    && rm -rf /tmp/build-bintos /tmp/build-xgmtool \
    && make -C "${GDK}" -f "${GDK}/makelib.gen" release \
    && make -C "${GDK}" -f "${GDK}/makelib.gen" debug

WORKDIR /workspace
