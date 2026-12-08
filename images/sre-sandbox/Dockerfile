# The remediation-agent's sandbox: agent-sandbox's HTTP runtime plus the tools to change and check
# app code and Helm charts. Built locally: scripts/build-image.sh sre-sandbox
# The runtime (POST /execute, /upload, GET /download... on :8888) is upstream's
# examples/python-runtime-sandbox/main.py at the v1.0.13 commit, fetched at build time and verified by
# checksum. Not sandboxd: the SDK needs gRPC/protobuf>=7 for it, the Agent Server pins protobuf<7.
FROM python:3.12-slim AS tools
ARG TARGETARCH
# Helm = the agent's validate_fix version; kubectl = the cluster's Kubernetes minor
ARG HELM_VERSION=v3.14.0
ARG KUBECTL_VERSION=v1.30.14
ARG KUBECONFORM_VERSION=v0.7.0
ARG AGENT_SANDBOX_COMMIT=6e91e34a435c820b91ca3130741d66e4a1c288ce
ARG RUNTIME_SHA256=62f6bbac801fe9529618a06a83e4a613ba77eb66236dc871dc1fef38f4e9a531
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \
 && curl -fsSL https://get.helm.sh/helm-${HELM_VERSION}-linux-${TARGETARCH}.tar.gz | tar xz -C /tmp \
 && curl -fsSLo /tmp/kubectl https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/${TARGETARCH}/kubectl \
 && curl -fsSL https://github.com/yannh/kubeconform/releases/download/${KUBECONFORM_VERSION}/kubeconform-linux-${TARGETARCH}.tar.gz | tar xz -C /tmp \
 && curl -fsSLo /tmp/runtime.py https://raw.githubusercontent.com/kubernetes-sigs/agent-sandbox/${AGENT_SANDBOX_COMMIT}/examples/python-runtime-sandbox/main.py \
 && echo "${RUNTIME_SHA256}  /tmp/runtime.py" | sha256sum -c -

FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates curl \
 && rm -rf /var/lib/apt/lists/* \
 && pip install --no-cache-dir pytest==8.3.4 fastapi==0.165.0 uvicorn==0.54.0 python-multipart==0.0.34 \
 && useradd -u 1000 -m -d /home/sandbox sandbox
COPY --from=tools /tmp/linux-*/helm /tmp/kubeconform /usr/local/bin/
COPY --from=tools --chmod=0755 /tmp/kubectl /usr/local/bin/kubectl
COPY --from=tools --chmod=0644 /tmp/runtime.py /opt/runtime/runtime.py
# /app is the writable workspace (an emptyDir in the SandboxTemplate) and the runtime's base dir;
# HOME lives there too so pip --user and helm caches are writable
ENV HOME=/app PIP_USER=1 PATH=/app/.local/bin:$PATH SANDBOX_BASE_DIR=/app SANDBOX_EXEC_TIMEOUT_SECONDS=600
USER 1000
WORKDIR /app
EXPOSE 8888
ENTRYPOINT ["uvicorn", "--app-dir", "/opt/runtime", "runtime:app", "--host", "0.0.0.0", "--port", "8888"]
