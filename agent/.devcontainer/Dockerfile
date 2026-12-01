FROM mcr.microsoft.com/devcontainers/cpp:3-debian13

ARG REINSTALL_CMAKE_VERSION_FROM_SOURCE="3.22.2"

# Optionally install the cmake for vcpkg
COPY ./reinstall-cmake.sh /tmp/

# 1. On remplace les dépôts http:// par https:// dans les fichiers de sources APT présents
RUN if [ -f /etc/apt/sources.list ]; then sed -i 's|http://|https://|g' /etc/apt/sources.list; fi \
    && if [ -d /etc/apt/sources.list.d ]; then find /etc/apt/sources.list.d -type f -exec sed -i 's|http://|https://|g' {} +; fi

# 2. On met à jour et on installe les paquets via HTTPS
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get -y install --no-install-recommends \
        python3-pybind11 \
        pybind11-dev \
        python3-dev \
        python3-pip \
        python3-tk \
        python3-venv \
        zstd \
        fonts-noto-color-emoji \
        fonts-noto-core \
        fonts-dejavu-core \
        fonts-noto-extra \
    && rm -rf /var/lib/apt/lists/*

RUN if [ "${REINSTALL_CMAKE_VERSION_FROM_SOURCE}" != "none" ]; then \
        chmod +x /tmp/reinstall-cmake.sh && /tmp/reinstall-cmake.sh ${REINSTALL_CMAKE_VERSION_FROM_SOURCE}; \
    fi \
    && rm -f /tmp/reinstall-cmake.sh

# Interface graphique Python
RUN python3 -m pip install --no-cache-dir --break-system-packages \
        "customtkinter>=5.2.2"

# [Optional] Uncomment this section to install additional vcpkg ports.
# RUN su vscode -c "${VCPKG_ROOT}/vcpkg install <your-port-name-here>"

# [Optional] Uncomment this section to install additional packages.
RUN apt-get update && export DEBIAN_FRONTEND=noninteractive \
    && apt-get -y install --no-install-recommends python3-pybind11 pybind11-dev python3-tk python3-venv \
    zstd \
    fonts-noto-color-emoji fonts-noto-core fonts-dejavu-core fonts-noto-extra

# ajouter installation ollama et opencode