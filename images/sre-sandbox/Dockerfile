# The remediation-agent's sandbox: agent-sandbox's HTTP runtime (runtime.py, vendored) plus the
# tools to change and check app code and Helm charts. Built locally: scripts/build-image.sh sre-sandbox
FROM python:3.12-slim AS tools
ARG TARGETARCH
# Helm = the agent's validate_fix version; kubectl = the cluster's Kubernetes minor
ARG HELM_VERSION=v3.14.0
ARG KUBECTL_VERSION=v1.30.14
ARG KUBECONFORM_VERSION=v0.7.0
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates \
 && curl -fsSL https://get.helm.sh/helm-${HELM_VERSION}-linux-${TARGETARCH}.tar.gz | tar xz -C /tmp \
 && curl -fsSLo /tmp/kubectl https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/${TARGETARCH}/kubectl \
 && curl -fsSL https://github.com/yannh/kubeconform/releases/download/${KUBECONFORM_VERSION}/kubeconform-linux-${TARGETARCH}.tar.gz | tar xz -C /tmp

FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates curl \
 && rm -rf /var/lib/apt/lists/* \
 && pip install --no-cache-dir pytest==8.3.4 fastapi==0.165.0 uvicorn==0.54.0 python-multipart==0.0.34 \
 && useradd -u 1000 -m -d /home/sandbox sandbox
COPY --from=tools /tmp/linux-*/helm /tmp/kubeconform /usr/local/bin/
COPY --from=tools --chmod=0755 /tmp/kubectl /usr/local/bin/kubectl
COPY runtime.py /opt/runtime/runtime.py
# /app is the writable workspace (an emptyDir in the SandboxTemplate) and the runtime's base dir;
# HOME lives there too so pip --user and helm caches are writable
ENV HOME=/app PIP_USER=1 PATH=/app/.local/bin:$PATH SANDBOX_BASE_DIR=/app SANDBOX_EXEC_TIMEOUT_SECONDS=600
USER 1000
WORKDIR /app
EXPOSE 8888
ENTRYPOINT ["uvicorn", "--app-dir", "/opt/runtime", "runtime:app", "--host", "0.0.0.0", "--port", "8888"]
