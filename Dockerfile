FROM devkitpro/devkitarm:latest
RUN apt-get update && apt-get install -y --no-install-recommends \
    clang libclang-dev llvm-dev default-jre-headless libssl-dev pkg-config \
    && rm -rf /var/lib/apt/lists/*
RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs -o /tmp/rustup-init.sh \
    && sh /tmp/rustup-init.sh -y --profile minimal --default-toolchain nightly \
    && rm /tmp/rustup-init.sh
ENV PATH="/root/.cargo/bin:${PATH}"
RUN rustup component add rust-src rustfmt --toolchain nightly \
    && cargo install cargo-3ds --locked
# Compile packaging tools against this image's libraries; release binaries
# require newer glibc/libstdc++ than the devkitPro base image provides.
RUN git clone --depth 1 --branch 1.2.3 https://github.com/carstene1ns/3ds-bannertool.git /tmp/bannertool-src \
    && cmake -S /tmp/bannertool-src -B /tmp/bannertool-build -DCMAKE_BUILD_TYPE=Release \
    && cmake --build /tmp/bannertool-build -j2 \
    && cmake --install /tmp/bannertool-build \
    && git clone --depth 1 --branch makerom-v0.19.0 https://github.com/3DSGuy/Project_CTR.git /tmp/project-ctr \
    && make -C /tmp/project-ctr/makerom deps \
    && make -C /tmp/project-ctr/makerom -j2 \
    && install /tmp/project-ctr/makerom/bin/makerom /usr/local/bin/makerom \
    && rm -rf /tmp/bannertool-src /tmp/bannertool-build /tmp/project-ctr
WORKDIR /work
ENTRYPOINT ["sh", "scripts/build.sh"]
